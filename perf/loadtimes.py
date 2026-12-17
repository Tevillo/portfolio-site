#!/usr/bin/env python3
"""Load-time suite for the site: how long each area takes, and how that moves.

    perf/loadtimes.py run                  measure everything, save, print a report
    perf/loadtimes.py run --only people    just one area (page path's first segment)
    perf/loadtimes.py report               trend of every check across past runs
    perf/loadtimes.py report --slowest     the slowest checks in the latest run
    perf/loadtimes.py report --markdown    trend lines with sparklines, as Markdown

Every command takes --history PATH to read and write a history file other than
the default; the GitHub workflow keeps its own on the `perf-history` branch.

Every run is appended to perf/history.jsonl (one JSON object per line) along
with the commit /version reports, so a change in timing can be lined up with
the deploy that caused it.

What is measured, and why each one:

  page        Each page on its own: HTML only. `server` is the time between the
              request being sent and the first byte coming back: the handler's
              work plus one network round trip (connect and TLS are excluded).
              `net` takes the round trip out too, so it is the handler's work
              alone. See `rtt` below.
  asset       Each rendition kind (thumb, preview, face, ...) fetched cold, as a
              first visit would.
  Any page, asset or revalidation whose net time is over SNAPPY_MS (100 ms, the
  usual limit for a response to feel instant) is marked `slow`.

  revalidate  The same assets fetched again with If-None-Match, which is what a
              browser does once its cached copy is past max-age. Should be a
              cheap 304; when it is not, the handler is doing real work before
              it gets to the ETag check (the /face problem fixed in d14727a).
  pageload    A page the way a browser loads it: the HTML, then every image,
              stylesheet and script it would fetch, six connections at a time.
              The terminal report shows the wall-clock number a visitor feels;
              the Markdown report shows the server's share of it with the
              network taken out (`page_work_ms`), so it only moves when the
              site does.

The round trip (`rtt`): each run first times /version, which does no work at
all, and keeps the median. Subtracting it from `server` gives `net`. On a LAN it
is under a millisecond and makes no difference; from GitHub's runners it is
~35 ms, and it varies between runs, which would otherwise read as every page on
the site getting slower or faster at once. Comparisons and trends use `net`.

URLs are discovered from sitemap.xml and the pages themselves, then sampled
deterministically (evenly spaced over the sorted list), so two runs measure the
same URLs and are comparable as long as the site's content has not moved.

Only GETs, and never /download, /archive or anything that writes a log, so a
run is invisible to the site's own records. Requests carry the User-Agent
`loadtimes/1` for filtering Caddy's access log.

Standard library only; timings come from curl, which is already a dependency of
every deploy script here.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import html.parser
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_BASE = "https://paulborrego.com"
HISTORY = Path(__file__).resolve().parent / "history.jsonl"
USER_AGENT = "loadtimes/1"

# Pages the sitemap leaves out but a visitor can reach. /archive is key-gated
# and logs access, so it is not here.
EXTRA_PAGES = [
    "/notify",
    "/share",
    "/share/status",
    "/nether",
    "/nether/graph",
    "/sitemap.xml",
    "/robots.txt",
    "/version",
]

# Areas with many pages are sampled; the rest are measured in full.
PAGES_PER_AREA = 3
ASSETS_PER_KIND = 4
# Asset path prefixes that are never fetched: downloads and the archive log.
NEVER_FETCH = ("/download/", "/archive", "/work/")
# Pages whose full browser load is timed. Areas with many pages get one sample.
PAGELOAD_PAGES = ["/", "/about", "/all", "/recent", "/people", "/work", "/nether"]
PAGELOAD_SAMPLED_AREAS = ["people", "roll", "portfolio"]
# A browser fetches lazy images only as they scroll into view. The first few
# are on screen at load, so that many count toward a page load.
LAZY_BUDGET = 12
BROWSER_CONNECTIONS = 6

# A change is called out only if it is both relatively and absolutely large,
# so a 3 ms page going to 5 ms does not read as a regression.
FLAG_RATIO = 1.25
FLAG_MIN_MS = 20.0

# The limit for feeling instant. About 100 ms is the long-standing rule of thumb
# (Card, Miller, Nielsen): a response inside it reads as immediate, and past it
# people notice they are waiting. Checked against this site: /about at ~270 ms
# of handler work was a wait you could feel, and at ~6 ms it is not.
#
# Applied to `net`, the handler's own work, because that is the part the site
# controls. A visitor's network adds its own round trips on top (from GitHub's
# runners, ~100 ms for a fresh connection), and a limit on the whole request
# would mark every page from there and none from the LAN. Not applied to full
# page loads: images arriving over the visitor's connection are a different
# kind of wait.
SNAPPY_MS = 100.0


# ----------------------------------------------------------------- fetching


@dataclass
class Sample:
    status: int
    server_ms: float  # request sent -> first byte: handler + one round trip
    total_ms: float  # whole request, connect included
    size: int
    etag: str | None = None
    body: str | None = None

    def ok(self) -> bool:
        return 200 <= self.status < 400

    def to_json(self) -> dict:
        return {
            "status": self.status,
            "server_ms": round(self.server_ms, 2),
            "total_ms": round(self.total_ms, 2),
            "size": self.size,
        }


def fetch(url: str, *, etag: str | None = None, keep_body: bool = False) -> Sample:
    """One GET through curl, with curl's own timers.

    Headers go to stdout ahead of the `-w` JSON, which is always the last line,
    so one process gives the status, the ETag and the timing together.
    """
    cmd = [
        "curl", "-s", "--compressed", "-A", USER_AGENT,
        "--max-time", "60",
        "-D", "-",
        "-w", "\n%{json}",
    ]
    if etag:
        cmd += ["-H", f"If-None-Match: {etag}"]
    body_path = None
    if keep_body:
        # A pipe would interleave body and headers; a temp file keeps them apart.
        fd, body_path = tempfile.mkstemp(prefix="loadtimes-")
        os.close(fd)
        cmd += ["-o", body_path]
    else:
        cmd += ["-o", "/dev/null"]
    cmd.append(url)

    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = proc.stdout.rstrip("\n")
    head, _, last = out.rpartition("\n")
    try:
        info = json.loads(last)
    except json.JSONDecodeError:
        return Sample(status=0, server_ms=0, total_ms=0, size=0)

    found_etag = None
    for line in head.splitlines():
        name, _, value = line.partition(":")
        if name.strip().lower() == "etag":
            found_etag = value.strip()

    body = None
    if body_path:
        p = Path(body_path)
        body = p.read_text(errors="replace")
        p.unlink(missing_ok=True)

    return Sample(
        status=int(info.get("http_code") or 0),
        server_ms=(info["time_starttransfer"] - info["time_pretransfer"]) * 1000,
        total_ms=info["time_total"] * 1000,
        size=int(info.get("size_download") or 0),
        etag=found_etag,
        body=body,
    )


# ---------------------------------------------------------------- discovery


class AssetParser(html.parser.HTMLParser):
    """What a browser would fetch on load, plus the links worth sampling."""

    def __init__(self) -> None:
        super().__init__()
        self.eager: list[str] = []  # fetched at load: css, js, icons, eager imgs
        self.lazy: list[str] = []  # loading="lazy" imgs, in document order
        self.links: list[str] = []  # <a href>, for discovering more pages

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if tag == "img" and a.get("src"):
            (self.lazy if a.get("loading") == "lazy" else self.eager).append(a["src"])
        elif tag == "script" and a.get("src"):
            self.eager.append(a["src"])
        elif tag == "link" and a.get("href"):
            rel = a.get("rel", "").lower().split()
            if {"stylesheet", "icon", "preload", "modulepreload"} & set(rel):
                self.eager.append(a["href"])
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])


def parse_page(body: str) -> AssetParser:
    p = AssetParser()
    p.feed(body)
    return p


def local_path(href: str, base: str) -> str | None:
    """The path of a same-site URL, or None for anything off-site."""
    u = urllib.parse.urlsplit(urllib.parse.urljoin(base + "/", href))
    if u.netloc and u.netloc != urllib.parse.urlsplit(base).netloc:
        return None
    if u.scheme not in ("http", "https", ""):
        return None
    return u.path + (f"?{u.query}" if u.query else "")


def area_of(path: str) -> str:
    seg = path.split("?")[0].strip("/").split("/")[0]
    return seg or "home"


def asset_kind(path: str) -> str:
    seg = path.split("?")[0].strip("/").split("/")[0]
    return seg or "?"


def spread(items: list[str], k: int) -> list[str]:
    """k items evenly spaced over the sorted list: stable across runs."""
    items = sorted(set(items))
    if len(items) <= k:
        return items
    step = (len(items) - 1) / (k - 1) if k > 1 else 0
    return [items[round(i * step)] for i in range(k)]


@dataclass
class Plan:
    pages: list[str] = field(default_factory=list)
    assets: dict[str, list[str]] = field(default_factory=dict)  # kind -> paths
    pageloads: list[str] = field(default_factory=list)


def discover(base: str, only: str | None) -> Plan:
    sitemap = fetch(base + "/sitemap.xml", keep_body=True)
    if not sitemap.ok() or not sitemap.body:
        sys.exit(f"could not read {base}/sitemap.xml (status {sitemap.status})")
    locs = re.findall(r"<loc>([^<]+)</loc>", sitemap.body)
    # The sitemap names the public host whatever --base is, so its entries are
    # taken by path alone: a local or staging server lists the production URLs.
    paths = [urllib.parse.urlsplit(l).path for l in locs] + EXTRA_PAGES

    by_area: dict[str, list[str]] = {}
    for p in paths:
        by_area.setdefault(area_of(p), []).append(p)

    # Pages reachable only by link from an index: a client job and a note.
    for index, area in (("/work", "work"), ("/nether", "nether")):
        if only and only != area:
            continue
        s = fetch(base + index, keep_body=True)
        if s.ok() and s.body:
            found = []
            for href in parse_page(s.body).links:
                p = local_path(href, base)
                if p and p.startswith(index + "/") and p.count("/") == 2:
                    found.append(p)
            by_area[area] = by_area.get(area, []) + spread(found, 1)

    plan = Plan()
    for area, ps in sorted(by_area.items()):
        if only and area != only:
            continue
        # Index pages are always kept; the long tail under them is sampled.
        top = [p for p in ps if p.count("/") <= 1]
        deep = [p for p in ps if p.count("/") > 1]
        plan.pages += sorted(set(top)) + spread(deep, PAGES_PER_AREA)

    # Assets: everything those pages would load, grouped by route, sampled.
    seen: dict[str, list[str]] = {}
    for page in plan.pages:
        if page.endswith((".xml", ".txt")) or page == "/version":
            continue
        s = fetch(base + page, keep_body=True)
        if not (s.ok() and s.body):
            continue
        parsed = parse_page(s.body)
        candidates = parsed.eager + parsed.lazy
        # Full-size images are linked, not embedded; sample them as their own kind.
        candidates += [h for h in parsed.links if h.startswith("/image/")]
        for href in candidates:
            p = local_path(href, base)
            if p and not p.startswith(NEVER_FETCH):
                seen.setdefault(asset_kind(p), []).append(p)
    plan.assets = {k: spread(v, ASSETS_PER_KIND) for k, v in sorted(seen.items())}

    for p in PAGELOAD_PAGES:
        if p in plan.pages:
            plan.pageloads.append(p)
    for area in PAGELOAD_SAMPLED_AREAS:
        deep = [p for p in plan.pages if area_of(p) == area and p.count("/") > 1]
        plan.pageloads += deep[:1]
    return plan


# ---------------------------------------------------------------- measuring


def median(xs: list[float]) -> float:
    return statistics.median(xs) if xs else 0.0


def check(kind: str, url_path: str, samples: list[Sample], **extra) -> dict:
    good = [s for s in samples if s.ok()]
    return {
        "id": f"{kind} {url_path}",
        "kind": kind,
        "path": url_path,
        "area": area_of(url_path) if kind in ("page", "pageload") else asset_kind(url_path),
        "samples": [s.to_json() for s in samples],
        "server_ms": round(median([s.server_ms for s in good]), 2),
        "total_ms": round(median([s.total_ms for s in good]), 2),
        "first_ms": round(samples[0].total_ms, 2) if samples else 0,
        "errors": sum(1 for s in samples if not s.ok()),
        **extra,
    }


def measure_pageload(base: str, page: str) -> dict:
    """HTML, then everything it loads, BROWSER_CONNECTIONS at a time."""
    t0 = time.perf_counter()
    html_sample = fetch(base + page, keep_body=True)
    assets: list[str] = []
    if html_sample.ok() and html_sample.body:
        parsed = parse_page(html_sample.body)
        for href in parsed.eager + parsed.lazy[:LAZY_BUDGET]:
            p = local_path(href, base)
            if p and not p.startswith(NEVER_FETCH):
                assets.append(p)
    assets = list(dict.fromkeys(assets))
    with cf.ThreadPoolExecutor(BROWSER_CONNECTIONS) as pool:
        results = list(pool.map(lambda p: (p, fetch(base + p)), assets))
    wall = (time.perf_counter() - t0) * 1000
    slowest = max(results, key=lambda r: r[1].total_ms, default=None)
    return {
        "wall_ms": round(wall, 2),
        "html_ms": round(html_sample.total_ms, 2),
        "assets": len(assets),
        "bytes": html_sample.size + sum(s.size for _, s in results),
        "errors": int(not html_sample.ok()) + sum(1 for _, s in results if not s.ok()),
        "slowest": slowest[0] if slowest else None,
        "slowest_ms": round(slowest[1].total_ms, 2) if slowest else 0,
        # Per-request first-byte times, in request order, so the report can
        # work out the server's share of the load with the network taken out.
        # See `page_work_ms`.
        "html_server_ms": round(html_sample.server_ms, 2),
        "asset_server_ms": [round(s.server_ms, 2) for _, s in results],
    }


def page_work_ms(load: dict, rtt: float | None) -> float | None:
    """How long the server spends delivering a page and everything it loads,
    with the network left out: the HTML's handler time, then the files' handler
    times laid over BROWSER_CONNECTIONS connections in request order, each
    taking the next free one, the way a browser fetches them.

    Wall time is the visitor's view, but it pays the round trip on every
    connection and request and the bandwidth on every byte, so it moves with
    the network between the runner and the site. This moves only when the site
    does. None for loads recorded before the per-file times were kept.
    """
    if "asset_server_ms" not in load:
        return None
    r = rtt or 0.0
    lanes = [0.0] * BROWSER_CONNECTIONS
    for t in load["asset_server_ms"]:
        i = lanes.index(min(lanes))
        lanes[i] += max(0.0, t - r)
    return max(0.0, load["html_server_ms"] - r) + max(lanes)


def run(args: argparse.Namespace) -> int:
    base = args.base.rstrip("/")
    version = fetch(base + "/version", keep_body=True)
    print(f"{base}  version {(version.body or '?').strip()}  reps {args.reps}", file=sys.stderr)

    plan = discover(base, args.only)
    n_assets = sum(len(v) for v in plan.assets.values())
    print(
        f"measuring {len(plan.pages)} pages, {n_assets} assets, "
        f"{len(plan.pageloads)} full page loads",
        file=sys.stderr,
    )

    # The network round trip, from an endpoint that does no work. At least five
    # samples whatever --reps is: every `net` figure in the run leans on it.
    rtt = median([fetch(base + "/version").server_ms for _ in range(max(args.reps, 5))])
    print(f"network round trip {fmt_ms(rtt)} ms", file=sys.stderr)

    results: list[dict] = []
    for page in plan.pages:
        results.append(check("page", page, [fetch(base + page) for _ in range(args.reps)]))
        progress(len(results))

    for kind, paths in plan.assets.items():
        for p in paths:
            cold = [fetch(base + p) for _ in range(args.reps)]
            results.append(check("asset", p, cold))
            tag = next((s.etag for s in cold if s.etag), None)
            if tag:
                again = [fetch(base + p, etag=tag) for _ in range(args.reps)]
                results.append(check("revalidate", p, again))
            progress(len(results))

    for page in plan.pageloads:
        loads = [measure_pageload(base, page) for _ in range(args.reps)]
        best = sorted(loads, key=lambda l: l["wall_ms"])[len(loads) // 2]
        results.append({
            "id": f"pageload {page}",
            "kind": "pageload",
            "path": page,
            "area": area_of(page),
            "total_ms": best["wall_ms"],
            "server_ms": best["html_ms"],
            "first_ms": loads[0]["wall_ms"],
            "errors": sum(l["errors"] for l in loads),
            "loads": loads,
        })
        progress(len(results))
    if sys.stderr.isatty():
        print(file=sys.stderr)

    record = {
        "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "base": base,
        "version": (version.body or "").strip() or None,
        "label": args.label,
        "reps": args.reps,
        "only": args.only,
        "rtt_ms": round(rtt, 2),
        "results": results,
    }
    previous = latest_runs(base, 1)
    if not args.dry_run:
        with HISTORY.open("a") as f:
            f.write(json.dumps(record) + "\n")
    print_run(record, previous[0] if previous else None)
    return 1 if any(r["errors"] for r in results) else 0


def progress(n: int) -> None:
    if not sys.stderr.isatty():
        return
    print(f"\r  {n} checks done", end="", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- reporting


def load_history() -> list[dict]:
    if not HISTORY.exists():
        return []
    runs = []
    for line in HISTORY.read_text().splitlines():
        line = line.strip()
        if line:
            runs.append(json.loads(line))
    return runs


def latest_runs(base: str, n: int) -> list[dict]:
    """The last n runs against this base, newest first. Partial (--only)
    runs count: a check missing from one is simply not compared."""
    return [r for r in load_history() if r["base"] == base][::-1][:n]


def fmt_ms(ms: float | None) -> str:
    if ms is None:
        return "—"
    return f"{ms:.0f}" if ms >= 10 else f"{ms:.1f}"


def fmt_delta(now: float, before: float | None) -> str:
    if before is None or before <= 0:
        return ""
    d = now - before
    flag = ""
    if now > before * FLAG_RATIO and d > FLAG_MIN_MS:
        flag = "  ▲ slower"
    elif before > now * FLAG_RATIO and -d > FLAG_MIN_MS:
        flag = "  ▼ faster"
    return f"{d:+.0f}{flag}"


def table(headers: list[str], rows: list[list[str]], right: set[int]) -> None:
    widths = [max(len(str(c)) for c in col) for col in zip(headers, *rows)] if rows else []
    if not rows:
        return
    def line(cells: list[str]) -> str:
        out = []
        for i, c in enumerate(cells):
            out.append(str(c).rjust(widths[i]) if i in right else str(c).ljust(widths[i]))
        return "  ".join(out).rstrip()
    print(line(headers))
    print(line(["-" * w for w in widths]))
    for r in rows:
        print(line(r))


def rtt_of(run: dict) -> float | None:
    """The run's network round trip. Runs from before it was recorded fall back
    to their own `/version` page check, which measured the same thing."""
    if run.get("rtt_ms") is not None:
        return run["rtt_ms"]
    for r in run["results"]:
        if r["id"] == "page /version":
            return r["server_ms"]
    return None


def net_ms(r: dict, rtt: float | None) -> float:
    """`server` with the round trip taken out: the handler's work alone.
    Never below zero, since the round trip is itself a median."""
    if rtt is None:
        return r["server_ms"]
    return max(0.0, r["server_ms"] - rtt)


def print_run(record: dict, previous: dict | None) -> None:
    before = {r["id"]: r for r in (previous or {}).get("results", [])}
    rtt, rtt_before = rtt_of(record), rtt_of(previous) if previous else None
    res = record["results"]
    when = record["ts"].replace("T", " ")[:16]
    print(f"\nRun {when} UTC  ·  {record['base']}  ·  version {record['version'] or '?'}")
    print(f"Network round trip {fmt_ms(rtt)} ms (from /version). "
          "net = server minus that: the handler's own work.")
    if previous:
        print(f"Δ is against {previous['ts'].replace('T', ' ')[:16]} "
              f"(version {previous.get('version') or '?'}), in ms of net")

    pages = [r for r in res if r["kind"] == "page"]
    if pages:
        print("\nPages — HTML only (net = handler work, server = + round trip, "
              "total = whole request)")
        rows = []
        for r in pages:
            b = before.get(r["id"])
            rows.append([
                r["area"], r["path"], fmt_ms(net_ms(r, rtt)), feel(net_ms(r, rtt)),
                fmt_ms(r["server_ms"]), fmt_ms(r["total_ms"]), fmt_ms(r["first_ms"]),
                f"{r['samples'][0]['size'] // 1024}K", err(r),
                fmt_delta(net_ms(r, rtt), b and net_ms(b, rtt_before)),
            ])
        table(["area", "path", "net", "feel", "server", "total", "first", "size", "", "Δ net"],
              rows, {2, 4, 5, 6, 7})

    for kind, title in (
        ("asset", "Assets — cold fetch, median over the sampled files of each kind"),
        ("revalidate", "Revalidation — If-None-Match, should be a fast 304"),
    ):
        group = [r for r in res if r["kind"] == kind]
        if not group:
            continue
        print(f"\n{title}")
        rows = []
        for k in sorted({r["area"] for r in group}):
            these = [r for r in group if r["area"] == k]
            net = median([net_ms(r, rtt) for r in these])
            worst = max(these, key=lambda r: r["server_ms"])
            was = [net_ms(before[r["id"]], rtt_before) for r in these if r["id"] in before]
            rows.append([
                k, str(len(these)), fmt_ms(net), fmt_ms(net_ms(worst, rtt)),
                feel(net_ms(worst, rtt)), short(worst["path"]),
                "ERR" if any(r["errors"] for r in these) else "",
                fmt_delta(net, median(was) if was else None),
            ])
        table(["kind", "n", "net", "worst", "feel", "worst file", "", "Δ net"],
              rows, {1, 2, 3})

    loads = [r for r in res if r["kind"] == "pageload"]
    if loads:
        print(f"\nFull page loads — HTML + what a browser fetches, {BROWSER_CONNECTIONS} at a time")
        rows = []
        for r in loads:
            mid = sorted(r["loads"], key=lambda l: l["wall_ms"])[len(r["loads"]) // 2]
            b = before.get(r["id"])
            rows.append([
                r["path"], fmt_ms(r["total_ms"]), fmt_ms(r["first_ms"]), str(mid["assets"]),
                f"{mid['bytes'] // 1024}K", f"{short(mid['slowest'] or '')} {fmt_ms(mid['slowest_ms'])}",
                err(r), fmt_delta(r["total_ms"], b and b["total_ms"]),
            ])
        table(["page", "wall", "first", "files", "bytes", "slowest file (ms)", "", "Δ wall"],
              rows, {1, 2, 3, 4})

    print_slowest(record, 8)
    slow = [r for r in res if r["kind"] in ("page", "asset", "revalidate")
            and net_ms(r, rtt) > SNAPPY_MS]
    print(f"\nSnappy limit {SNAPPY_MS:.0f} ms of handler work: ", end="")
    if slow:
        print(f"{len(slow)} over it")
        for r in sorted(slow, key=lambda r: -r["server_ms"]):
            print(f"  {fmt_ms(net_ms(r, rtt)):>5} ms  {r['id']}")
    else:
        print("everything is under it")
    errors = [r for r in res if r["errors"]]
    if errors:
        print("\nErrors")
        for r in errors:
            codes = sorted({s["status"] for s in r.get("samples", [])} - {200, 304})
            print(f"  {r['id']}  status {codes or '(asset failures in page load)'}")


def print_slowest(run: dict, n: int) -> None:
    rtt = rtt_of(run)
    single = [r for r in run["results"] if r["kind"] in ("page", "asset", "revalidate")]
    single.sort(key=lambda r: r["server_ms"], reverse=True)
    print(f"\nSlowest {n} single requests by handler time (net)")
    table(["net", "check"], [[fmt_ms(net_ms(r, rtt)), r["id"]] for r in single[:n]], {0})


def feel(net: float) -> str:
    """The snappy-limit verdict: `slow` past SNAPPY_MS of handler work, `ok`
    otherwise. Always filled in, so a blank never has to be read as a pass."""
    return "slow" if net > SNAPPY_MS else "ok"


def err(r: dict) -> str:
    return "ERR" if r["errors"] else ""


def short(path: str, width: int = 40) -> str:
    path = urllib.parse.unquote(path)
    return path if len(path) <= width else "…" + path[-(width - 1):]


def rows_for(run: dict) -> dict[str, float]:
    """One number per check in a run, keyed for lining runs up.

    Pages and page loads per path; assets folded to one row per kind, since the
    sampled files themselves change as photographs are added.
    """
    rtt = rtt_of(run)
    out: dict[str, float] = {}
    kinds: dict[str, list[float]] = {}
    for r in run["results"]:
        if r["kind"] == "page":
            out[f"{'page':<10} {r['path']}"] = net_ms(r, rtt)
        elif r["kind"] == "pageload":
            works = [w for w in (page_work_ms(l, rtt) for l in r.get("loads", [])) if w is not None]
            if works:
                out[f"{'pageload':<10} {r['path']}"] = median(works)
        else:
            kinds.setdefault(f"{r['kind']:<10} {r['area']}", []).append(net_ms(r, rtt))
    for k, v in kinds.items():
        out[k] = median(v)
    return out


SPARK = "▁▂▃▄▅▆▇█"


def sparkline(values: list[float | None]) -> str:
    """Oldest to newest. A gap is a run that did not measure this check (an
    --only run, or a page that was not there yet).

    Scaled from the row's best value over a span of at least half its worst,
    so run-to-run noise (82 ms, then 83) stays flat and only a change worth
    seeing climbs the blocks. A row scaled to its own min and max draws a
    1 ms wobble as a full-height jump.
    """
    present = [v for v in values if v is not None]
    if not present:
        return ""
    lo, hi = min(present), max(present)
    span = max(hi - lo, hi * 0.5, 1.0)
    out = []
    for v in values:
        if v is None:
            out.append(" ")
        else:
            out.append(SPARK[min(len(SPARK) - 1, int((v - lo) / span * len(SPARK)))])
    return "".join(out)


KIND_LABELS = {
    "page": "page",
    "pageload": "full page",
    "asset": "images",
    "revalidate": "revalidation",
}


def describe(key: str) -> tuple[str, str]:
    """A report key as (kind label, readable name)."""
    kind, name = key.split(maxsplit=1)
    name = urllib.parse.unquote(name)
    return KIND_LABELS.get(kind, kind), name


def outliers(per_run: list[dict[str, float]], last: dict) -> list[str]:
    """What in the latest run is worth a look, as one line each.

    Three kinds: over the snappy limit; well above the check's own usual value
    (FLAG_RATIO and FLAG_MIN_MS over its median across the runs shown); and
    anything that returned an error.
    """
    found: list[str] = []
    latest = per_run[-1]
    for key in sorted(latest):
        value = latest[key]
        label, name = describe(key)
        history = [pr[key] for pr in per_run if key in pr]
        usual = median(history)
        reasons = []
        if value > SNAPPY_MS:
            reasons.append(f"over the {SNAPPY_MS:.0f} ms limit for feeling instant")
        if value > usual * FLAG_RATIO and value - usual > FLAG_MIN_MS:
            reasons.append(f"well above its usual {fmt_ms(usual)} ms")
        if reasons:
            found.append(f"- `{name}` ({label}): {fmt_ms(value)} ms, {' and '.join(reasons)}")
    for r in last["results"]:
        if r["errors"]:
            label, name = describe(r["id"])
            codes = sorted({sm["status"] for sm in r.get("samples", [])} - {200, 304})
            detail = f"returned {', '.join(map(str, codes))}" if codes else "a file it loads failed"
            found.append(f"- `{name}` ({label}): error, {detail}")
    return found


def markdown_report(runs: list[dict]) -> str:
    """The trend report: outliers first, then one line per check across the
    given runs, oldest first.

    Every figure is the server's own work. The network between the runner and
    the site is taken out of all of them: pages and files have the round trip
    subtracted, and full pages are the server's share of the load (see
    `page_work_ms`). So a figure moves when the site does, not when the
    runner's network does.

    Written for GitHub to render, as the `perf-history` branch's README and each
    workflow run's summary.
    """
    per_run = [rows_for(r) for r in runs]
    keys = sorted({k for pr in per_run for k in pr})
    first, last = runs[0], runs[-1]

    found = outliers(per_run, last)
    lines = ["# Load times", "", "## Outliers", ""]
    lines += found or ["No outliers in the latest run."]
    lines += [
        "",
        f"Latest run {last['ts'][:16].replace('T', ' ')} UTC, version "
        f"`{last.get('version') or '?'}`. {len(runs)} run{'s' if len(runs) != 1 else ''} "
        f"since {first['ts'][:10]}.",
        "",
        "All times are the server's own work, in milliseconds, with the network "
        "between the runner and the site taken out. **feel** is `ok` within "
        f"{SNAPPY_MS:.0f} ms, the usual limit for a response to feel instant, and "
        "**slow** past it. **▲** marks a value well above its usual "
        f"(over {FLAG_RATIO:.2f}× and {FLAG_MIN_MS:.0f} ms above the median).",
        "",
    ]

    sections = [
        ("page", "Pages", "The HTML alone."),
        ("pageload", "Full pages",
         f"The HTML and every file a browser loads with it, {BROWSER_CONNECTIONS} at a time."),
        ("asset", "Images, by kind", "A first fetch of each kind, median of the sampled files."),
        ("revalidate", "Revalidation, by kind",
         "A repeat fetch of a file the browser already has. Should be a quick 304."),
    ]
    for kind, title, blurb in sections:
        these = [k for k in keys if k.split()[0] == kind]
        if not these:
            continue
        lines += [f"## {title}", "", blurb, "",
                  "| check | latest | feel | median | best | worst | trend |",
                  "| --- | ---: | --- | ---: | ---: | ---: | --- |"]
        for k in these:
            values = [pr.get(k) for pr in per_run]
            present = [v for v in values if v is not None]
            latest = values[-1]
            mid = median(present)
            flag = ""
            if latest is not None and latest > mid * FLAG_RATIO and latest - mid > FLAG_MIN_MS:
                flag = " ▲"
            verdict = "—" if latest is None else feel(latest)
            if verdict == "slow":
                verdict = "**slow**"
            name = describe(k)[1].replace("|", "\\|")
            lines.append(
                f"| `{name}` | {fmt_ms(latest)}{flag} | {verdict} | {fmt_ms(mid)} | "
                f"{fmt_ms(min(present))} | {fmt_ms(max(present))} | `{sparkline(values)}` |"
            )
        lines.append("")

    # Where the deployed build changed, so a step in a trend line can be put
    # against the deploy that made it.
    deploys = []
    for r in runs:
        v = r.get("version") or "?"
        if not deploys or deploys[-1][1] != v:
            deploys.append((r["ts"][:16].replace("T", " "), v))
    lines += ["## Deploys seen", "", "| first measured (UTC) | version |", "| --- | --- |"]
    lines += [f"| {when} | `{v}` |" for when, v in deploys]
    return "\n".join(lines) + "\n"


def report(args: argparse.Namespace) -> int:
    base = args.base.rstrip("/")
    runs = latest_runs(base, args.last)[::-1]  # oldest first, for reading left to right
    if not runs:
        print(f"no runs recorded for {base} in {HISTORY}")
        return 1
    if args.slowest:
        print_slowest(runs[-1], 25)
        return 0

    if args.markdown:
        print(markdown_report(runs))
        return 0

    per_run = [rows_for(r) for r in runs]
    keys = sorted({k for pr in per_run for k in pr})
    if args.only:
        keys = [k for k in keys if area_of(k.split(maxsplit=1)[1]) == args.only
                or k.split()[-1] == args.only]
    headers = ["check"] + [r["ts"][5:16].replace("T", " ") for r in runs]
    rows = [[short(k, 52)] + [fmt_ms(pr.get(k)) for pr in per_run] for k in keys]
    print("ms — page/asset/revalidate: net (handler work, round trip removed); "
          "pageload: wall time")
    print("versions: " + "  ".join(f"{r['ts'][5:10]}={r.get('version') or '?'}" for r in runs))
    print()
    table(headers, rows, set(range(1, len(headers))))
    return 0


def main() -> int:
    global HISTORY
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="measure the site and record the result")
    r.add_argument("--base", default=DEFAULT_BASE, help=f"site to measure (default {DEFAULT_BASE})")
    r.add_argument("--reps", type=int, default=3, help="requests per check; the median is kept (default 3)")
    r.add_argument("--only", help="one area, e.g. people, roll, nether, face")
    r.add_argument("--label", help="a note saved with the run, e.g. 'after people cache'")
    r.add_argument("--dry-run", action="store_true", help="print the report without saving it")
    r.add_argument("--history", type=Path, help=f"history file (default {HISTORY})")
    r.set_defaults(func=run)

    p = sub.add_parser("report", help="show recorded runs side by side")
    p.add_argument("--base", default=DEFAULT_BASE)
    p.add_argument("--last", type=int, default=8, help="how many runs to show (default 8)")
    p.add_argument("--only", help="one area")
    p.add_argument("--slowest", action="store_true", help="the slowest checks in the latest run")
    p.add_argument("--markdown", action="store_true", help="trend lines with sparklines, as Markdown")
    p.add_argument("--history", type=Path, help=f"history file (default {HISTORY})")
    p.set_defaults(func=report)

    args = ap.parse_args()
    if args.history:
        HISTORY = args.history
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
