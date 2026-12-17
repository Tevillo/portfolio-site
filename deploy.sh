#!/usr/bin/env bash
# Put a new build live on the server: install, restart, check.
#
# Usage: ./deploy.sh             install the binary ./build.sh staged on the desktop
#        ./deploy.sh --build     build it here instead, when the desktop is not
#                                available: pull, compile, warm (slow on this CPU)
#        ./deploy.sh --rollback  put the previous binary back
#
# Run on the server. Normally the desktop has already done the heavy work
# (build.sh: compile, test, publish the database, warm), so this is quick and
# does almost nothing on the server's CPU.
#
# Every mode ends the same way: restart the service, then check that the new
# binary is the one answering (its /version must match the build id it should
# report) and that the main pages load. If the check fails, the previous binary
# is put back and restarted, so a bad deploy undoes itself.

set -euo pipefail

mode=staged
case "${1:-}" in
"") ;;
--build) mode=build ;;
--rollback) mode=rollback ;;
*)
    sed -n '4,8p' "$0" | sed 's/^# \{0,1\}//' >&2
    exit 2
    ;;
esac

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$script_dir"
service="portfolio-site.service"
live="$script_dir/portfolio-site"
prev="$script_dir/portfolio-site.prev"
local_url="http://127.0.0.1:3000"

if ! systemctl cat "$service" >/dev/null 2>&1; then
    echo "error: no $service here. deploy.sh runs on the server; on the desktop" >&2
    echo "use ./build.sh, then run this on the server." >&2
    exit 1
fi

step() { printf '\n== %s\n' "$*"; }

# The build id the server reports at /version: the newest mtime, in hex seconds,
# of the binary and the top-level entries of static/. Same rule as
# views::build_id, so the check knows which process answered.
expected_build_id() {
    local newest
    newest="$( { stat -c %Y "$live"; find static -mindepth 1 -maxdepth 1 -printf '%T@\n'; } \
        | cut -d. -f1 | sort -n | tail -1)"
    printf '%x' "$newest"
}

# Does this binary run on this machine at all? A build from a newer system can
# need a newer glibc or CPU than the server has; better to find out before the
# restart than after. Any subcommand it does not know prints its usage.
runs_here() {
    local out
    # It exits 2 after printing the usage, so only the output is checked.
    out="$("$1" help 2>&1 || true)"
    [[ "$out" == *"usage:"* ]]
}

install() {
    local candidate="$1"
    if ! runs_here "$candidate"; then
        echo "error: $candidate does not run on this machine:" >&2
        "$candidate" help 2>&1 | head -5 >&2 || true
        exit 1
    fi
    if cmp -s "$candidate" "$live"; then
        echo "that binary is already live"
        return 1
    fi
    # The live binary becomes the rollback target. Copied, then renamed into
    # place, so ./portfolio-site is never half-written; the running process
    # keeps its own copy until the restart.
    cp -p "$live" "$prev.tmp" && mv -f "$prev.tmp" "$prev"
    cp "$candidate" "$live.tmp" && mv -f "$live.tmp" "$live"
    echo "installed $candidate"
}

restart_and_check() {
    step "restart"
    sudo systemctl restart "$service"
    local want got=""
    want="$(expected_build_id)"
    for _ in $(seq 60); do
        got="$(curl -fsS --max-time 2 "$local_url/version" 2>/dev/null || true)"
        [[ "$got" == "$want" ]] && break
        sleep 0.5
    done
    if [[ "$got" != "$want" ]]; then
        echo "error: /version answered '${got:-nothing}', expected '$want'" >&2
        return 1
    fi
    echo "up, build $got"

    step "check"
    local path code failed=0
    for path in / /about /people /all /recent /work; do
        code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$local_url$path" || echo 000)"
        printf '  %-8s %s\n' "$path" "$code"
        [[ "$code" == 200 ]] || failed=1
    done
    return "$failed"
}

rollback_now() {
    if [[ ! -x "$prev" ]]; then
        echo "error: no previous binary at $prev to go back to" >&2
        exit 1
    fi
    cp -p "$prev" "$live.tmp" && mv -f "$live.tmp" "$live"
    echo "restored $prev"
}

case "$mode" in
staged)
    step "install the staged build"
    if [[ ! -x staged/portfolio-site ]]; then
        echo "error: nothing staged. Run ./build.sh on the desktop first, or" >&2
        echo "./deploy.sh --build to build here." >&2
        exit 1
    fi
    cat staged/BUILD 2>/dev/null || true
    install staged/portfolio-site || { echo "nothing to deploy"; exit 0; }
    ;;
build)
    step "build here"
    git pull --ff-only
    cargo build --release
    install target/release/portfolio-site || { echo "nothing to deploy"; exit 0; }
    # The desktop did not warm for this build, so do it here.
    step "warm"
    "$live" warm
    ;;
rollback)
    step "roll back"
    rollback_now
    restart_and_check || { echo "error: the rollback did not come up cleanly either; see journalctl -u $service" >&2; exit 1; }
    echo; echo "rolled back"
    exit 0
    ;;
esac

if restart_and_check; then
    echo; echo "deployed"
else
    echo >&2
    echo "the deploy failed its check; putting the previous binary back" >&2
    rollback_now
    if restart_and_check; then
        echo "rolled back to the previous binary; the failed one is still in staged/ (or target/)" >&2
    else
        echo "error: the previous binary did not come up cleanly either; see journalctl -u $service" >&2
    fi
    exit 1
fi
