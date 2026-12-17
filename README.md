# Load times

3 runs against https://paulborrego.com, 2026-12-17 16:28 to 2026-12-17 17:08 UTC. Written by `perf/loadtimes.py report --markdown`; the raw runs are `history.jsonl` beside this file.

Milliseconds. Pages, assets and revalidation are the handler's own work: time to first byte minus the run's network round trip, measured on `/version`, which does no work. Page loads are wall time for the HTML and everything it loads. **slow** marks a latest value over 100 ms of handler work, the usual limit for a response to feel instant (pages, assets and revalidation only). **▲** marks a latest value well above the median (more than 1.25× and 20 ms).

## Pages

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 16 | 16 | 15 | 326 | `█▁▁` |
| `/about` | 9.9 | 9.9 | 5.8 | 323 | `█▁▁` |
| `/all` | 80 | 80 | 78 | 80 | `▁▁▁` |
| `/nether` | 7.2 | 4.7 | 3.4 | 7.2 | `▁▃█` |
| `/nether/Buy Guide` | 7.1 | 7.1 | 6.8 | 7.3 | `▁▂▁` |
| `/nether/graph` | 13 | 13 | 12 | 14 | `▂▁▁` |
| `/notify` | 1.8 | 1.4 | 1.2 | 1.8 | `▁▂▅` |
| `/people` | 2.0 | 1.6 | 1.2 | 2.0 | `▄▁▇` |
| `/people/Aden L` | 17 | 17 | 16 | 17 | `▁▁▁` |
| `/people/Joel` | 14 | 13 | 13 | 14 | `▁▁▁` |
| `/people/Seve` | 40 | 42 | 40 | 42 | `▁▁▁` |
| `/portfolio/misc` | 32 | 32 | 29 | 287 | `█▁▁` |
| `/portfolio/pastel` | 15 | 15 | 13 | 282 | `█▁▁` |
| `/portfolio/wedding` | 15 | 15 | 14 | 281 | `█▁▁` |
| `/recent` | 29 | 29 | 24 | 29 | `▁▃▃` |
| `/robots.txt` | 1.0 | 0.5 | 0.4 | 1.0 | `▁▁▅` |
| `/roll/2023/First-Outing` | 3.3 | 3.3 | 2.9 | 3.6 | `▄▁▃` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 5.0 | 3.6 | 3.3 | 5.0 | `▁▁▆` |
| `/roll/2026/zoo-with-fam` | 4.7 | 4.0 | 3.9 | 4.7 | `▁▁▃` |
| `/share` | 2.3 | 1.3 | 1.2 | 2.3 | `▁▁█` |
| `/share/status` | 4.5 | 3.5 | 3.5 | 4.5 | `▁▁▄` |
| `/sitemap.xml` | 63 | 63 | 63 | 288 | `█▁▁` |
| `/version` | 0.9 | 0.0 | 0.0 | 0.9 | `▁▁▇` |
| `/work` | 18 | 16 | 10 | 18 | `▁▆▇` |
| `/work/eliana-grad` | 37 | 36 | 32 | 37 | `▁▂▂` |

## Full page loads

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 938 | 804 | 657 | 938 | `▃▁▅` |
| `/about` | 621 | 621 | 464 | 661 | `▅▁▄` |
| `/all` | 1334 ▲ | 953 | 734 | 1334 | `▁▃█` |
| `/nether` | 491 ▲ | 324 | 252 | 491 | `▁▃█` |
| `/people` | 939 ▲ | 664 | 462 | 939 | `▁▄█` |
| `/people/Aden L` | 1153 ▲ | 813 | 579 | 1153 | `▁▄█` |
| `/portfolio/misc` | 1134 ▲ | 879 | 756 | 1134 | `▂▁▆` |
| `/recent` | 1192 ▲ | 817 | 601 | 1192 | `▁▃█` |
| `/roll/2023/First-Outing` | 1164 ▲ | 822 | 570 | 1164 | `▁▄█` |
| `/work` | 699 ▲ | 445 | 314 | 699 | `▁▃█` |

## Assets, by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 1.8 | 0.7 | 0.7 | 1.8 | `▁▁█` |
| `image` | 2.2 | 1.5 | 1.4 | 2.2 | `▁▁▆` |
| `preview` | 1.9 | 1.1 | 0.9 | 1.9 | `▃▁█` |
| `static` | 2.2 | 1.2 | 1.2 | 2.2 | `▁▁█` |
| `thumb` | 1.9 | 0.9 | 0.6 | 1.9 | `▂▁█` |

## Revalidation (304), by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 1.4 | 0.8 | 0.6 | 1.4 | `▂▁█` |
| `image` | 0.9 | 0.6 | 0.4 | 0.9 | `▃▁▅` |
| `preview` | 1.4 | 0.7 | 0.5 | 1.4 | `▂▁█` |
| `thumb` | 1.7 | 0.7 | 0.5 | 1.7 | `▂▁█` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

