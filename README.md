# Load times

1 run against https://paulborrego.com, 2026-12-17 16:28 to 2026-12-17 16:28 UTC. Written by `perf/loadtimes.py report --markdown`; the raw runs are `history.jsonl` beside this file.

Milliseconds. Pages, assets and revalidation are server time (request sent to first byte); page loads are wall time for the HTML and everything it loads. **▲** marks a latest value well above the median (more than 1.25× and 20 ms).

## Pages

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 352 | 352 | 352 | 352 | `▁` |
| `/about` | 349 | 349 | 349 | 349 | `▁` |
| `/all` | 106 | 106 | 106 | 106 | `▁` |
| `/nether` | 29 | 29 | 29 | 29 | `▁` |
| `/nether/Buy Guide` | 33 | 33 | 33 | 33 | `▁` |
| `/nether/graph` | 40 | 40 | 40 | 40 | `▁` |
| `/notify` | 27 | 27 | 27 | 27 | `▁` |
| `/people` | 28 | 28 | 28 | 28 | `▁` |
| `/people/Aden L` | 43 | 43 | 43 | 43 | `▁` |
| `/people/Joel` | 39 | 39 | 39 | 39 | `▁` |
| `/people/Seve` | 68 | 68 | 68 | 68 | `▁` |
| `/portfolio/misc` | 313 | 313 | 313 | 313 | `▁` |
| `/portfolio/pastel` | 308 | 308 | 308 | 308 | `▁` |
| `/portfolio/wedding` | 307 | 307 | 307 | 307 | `▁` |
| `/recent` | 50 | 50 | 50 | 50 | `▁` |
| `/robots.txt` | 26 | 26 | 26 | 26 | `▁` |
| `/roll/2023/First-Outing` | 30 | 30 | 30 | 30 | `▁` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 29 | 29 | 29 | 29 | `▁` |
| `/roll/2026/zoo-with-fam` | 30 | 30 | 30 | 30 | `▁` |
| `/share` | 27 | 27 | 27 | 27 | `▁` |
| `/share/status` | 30 | 30 | 30 | 30 | `▁` |
| `/sitemap.xml` | 314 | 314 | 314 | 314 | `▁` |
| `/version` | 26 | 26 | 26 | 26 | `▁` |
| `/work` | 36 | 36 | 36 | 36 | `▁` |
| `/work/eliana-grad` | 58 | 58 | 58 | 58 | `▁` |

## Full page loads

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 804 | 804 | 804 | 804 | `▁` |
| `/about` | 661 | 661 | 661 | 661 | `▁` |
| `/all` | 734 | 734 | 734 | 734 | `▁` |
| `/nether` | 252 | 252 | 252 | 252 | `▁` |
| `/people` | 462 | 462 | 462 | 462 | `▁` |
| `/people/Aden L` | 579 | 579 | 579 | 579 | `▁` |
| `/portfolio/misc` | 879 | 879 | 879 | 879 | `▁` |
| `/recent` | 601 | 601 | 601 | 601 | `▁` |
| `/roll/2023/First-Outing` | 570 | 570 | 570 | 570 | `▁` |
| `/work` | 314 | 314 | 314 | 314 | `▁` |

## Assets, by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 27 | 27 | 27 | 27 | `▁` |
| `image` | 27 | 27 | 27 | 27 | `▁` |
| `preview` | 27 | 27 | 27 | 27 | `▁` |
| `static` | 27 | 27 | 27 | 27 | `▁` |
| `thumb` | 27 | 27 | 27 | 27 | `▁` |

## Revalidation (304), by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 27 | 27 | 27 | 27 | `▁` |
| `image` | 27 | 27 | 27 | 27 | `▁` |
| `preview` | 27 | 27 | 27 | 27 | `▁` |
| `thumb` | 27 | 27 | 27 | 27 | `▁` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |

