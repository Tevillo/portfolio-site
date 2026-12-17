# Load times

2 runs against https://paulborrego.com, 2026-12-17 16:28 to 2026-12-17 16:32 UTC. Written by `perf/loadtimes.py report --markdown`; the raw runs are `history.jsonl` beside this file.

Milliseconds. Pages, assets and revalidation are server time (request sent to first byte); page loads are wall time for the HTML and everything it loads. **▲** marks a latest value well above the median (more than 1.25× and 20 ms).

## Pages

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 54 | 203 | 54 | 352 | `█▁` |
| `/about` | 45 | 197 | 45 | 349 | `█▁` |
| `/all` | 117 | 111 | 106 | 117 | `▁▂` |
| `/nether` | 44 | 37 | 29 | 44 | `▁▆` |
| `/nether/Buy Guide` | 46 | 40 | 33 | 46 | `▁▅` |
| `/nether/graph` | 51 | 46 | 40 | 51 | `▁▄` |
| `/notify` | 41 | 34 | 27 | 41 | `▁▆` |
| `/people` | 40 | 34 | 28 | 40 | `▁▆` |
| `/people/Aden L` | 55 | 49 | 43 | 55 | `▁▄` |
| `/people/Joel` | 52 | 46 | 39 | 52 | `▁▄` |
| `/people/Seve` | 81 | 74 | 68 | 81 | `▁▃` |
| `/portfolio/misc` | 68 | 190 | 68 | 313 | `█▁` |
| `/portfolio/pastel` | 52 | 180 | 52 | 308 | `█▁` |
| `/portfolio/wedding` | 53 | 180 | 53 | 307 | `█▁` |
| `/recent` | 68 | 59 | 50 | 68 | `▁▅` |
| `/robots.txt` | 40 | 33 | 26 | 40 | `▁▆` |
| `/roll/2023/First-Outing` | 42 | 36 | 30 | 42 | `▁▅` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 43 | 36 | 29 | 43 | `▁▆` |
| `/roll/2026/zoo-with-fam` | 43 | 37 | 30 | 43 | `▁▅` |
| `/share` | 40 | 34 | 27 | 40 | `▁▆` |
| `/share/status` | 43 | 36 | 30 | 43 | `▁▅` |
| `/sitemap.xml` | 102 | 208 | 102 | 314 | `█▁` |
| `/version` | 39 | 33 | 26 | 39 | `▁▆` |
| `/work` | 55 | 46 | 36 | 55 | `▁▆` |
| `/work/eliana-grad` | 75 | 67 | 58 | 75 | `▁▄` |

## Full page loads

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 657 | 731 | 657 | 804 | `▃▁` |
| `/about` | 464 | 563 | 464 | 661 | `▅▁` |
| `/all` | 953 | 843 | 734 | 953 | `▁▄` |
| `/nether` | 324 | 288 | 252 | 324 | `▁▄` |
| `/people` | 664 | 563 | 462 | 664 | `▁▅` |
| `/people/Aden L` | 813 | 696 | 579 | 813 | `▁▅` |
| `/portfolio/misc` | 756 | 818 | 756 | 879 | `▃▁` |
| `/recent` | 817 | 709 | 601 | 817 | `▁▅` |
| `/roll/2023/First-Outing` | 822 | 696 | 570 | 822 | `▁▅` |
| `/work` | 445 | 379 | 314 | 445 | `▁▅` |

## Assets, by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 40 | 33 | 27 | 40 | `▁▆` |
| `image` | 41 | 34 | 27 | 41 | `▁▆` |
| `preview` | 40 | 34 | 27 | 40 | `▁▆` |
| `static` | 40 | 34 | 27 | 40 | `▁▆` |
| `thumb` | 40 | 33 | 27 | 40 | `▁▆` |

## Revalidation (304), by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 40 | 33 | 27 | 40 | `▁▆` |
| `image` | 40 | 33 | 27 | 40 | `▁▆` |
| `preview` | 40 | 33 | 27 | 40 | `▁▆` |
| `thumb` | 40 | 33 | 27 | 40 | `▁▆` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

