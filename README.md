# Load times

4 runs against https://paulborrego.com, 2026-12-17 16:28 to 2026-12-17 17:17 UTC. Written by `perf/loadtimes.py report --markdown`; the raw runs are `history.jsonl` beside this file.

Milliseconds. Pages, assets and revalidation are the handler's own work: time to first byte minus the run's network round trip, measured on `/version`, which does no work. Page loads are wall time for the HTML and everything it loads. **slow** marks a latest value over 100 ms of handler work, the usual limit for a response to feel instant (pages, assets and revalidation only). **▲** marks a latest value well above the median (more than 1.25× and 20 ms).

## Pages

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 18 | 17 | 15 | 326 | `█▁▁▁` |
| `/about` | 7.1 | 8.5 | 5.8 | 323 | `█▁▁▁` |
| `/all` | 79 | 79 | 78 | 80 | `▁▁▁▁` |
| `/nether` | 6.2 | 5.4 | 3.4 | 7.2 | `▁▃█▆` |
| `/nether/Buy Guide` | 8.0 | 7.2 | 6.8 | 8.0 | `▁▁▁▃` |
| `/nether/graph` | 14 | 13 | 12 | 14 | `▂▁▁▃` |
| `/notify` | 3.8 | 1.6 | 1.2 | 3.8 | `▁▁▂█` |
| `/people` | 3.4 | 1.8 | 1.2 | 3.4 | `▂▁▄█` |
| `/people/Aden L` | 19 | 17 | 16 | 19 | `▁▁▁▃` |
| `/people/Joel` | 15 | 14 | 13 | 15 | `▁▁▁▃` |
| `/people/Seve` | 37 | 41 | 37 | 42 | `▂▂▂▁` |
| `/portfolio/misc` | 33 | 33 | 29 | 287 | `█▁▁▁` |
| `/portfolio/pastel` | 16 | 16 | 13 | 282 | `█▁▁▁` |
| `/portfolio/wedding` | 16 | 16 | 14 | 281 | `█▁▁▁` |
| `/recent` | 29 | 29 | 24 | 29 | `▁▃▃▃` |
| `/robots.txt` | 0.2 | 0.5 | 0.2 | 1.0 | `▂▃▇▁` |
| `/roll/2023/First-Outing` | 5.4 | 3.5 | 2.9 | 5.4 | `▃▁▂█` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 3.5 | 3.6 | 3.3 | 5.0 | `▁▁▆▁` |
| `/roll/2026/zoo-with-fam` | 6.7 | 4.4 | 3.9 | 6.7 | `▁▁▂▇` |
| `/share` | 3.6 | 1.8 | 1.2 | 3.6 | `▁▁▄█` |
| `/share/status` | 4.0 | 3.8 | 3.5 | 4.5 | `▁▁▄▂` |
| `/sitemap.xml` | 65 | 64 | 63 | 288 | `█▁▁▁` |
| `/version` | 2.7 | 0.4 | 0.0 | 2.7 | `▁▁▃█` |
| `/work` | 16 | 16 | 10 | 18 | `▁▆▇▆` |
| `/work/eliana-grad` | 39 | 37 | 32 | 39 | `▁▂▂▃` |

## Full page loads

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 550 | 731 | 550 | 938 | `▅▂▇▁` |
| `/about` | 359 | 543 | 359 | 661 | `█▃▇▁` |
| `/all` | 876 | 914 | 734 | 1334 | `▁▃█▂` |
| `/nether` | 289 | 306 | 252 | 491 | `▁▃█▂` |
| `/people` | 572 | 618 | 462 | 939 | `▁▄█▂` |
| `/people/Aden L` | 706 | 759 | 579 | 1153 | `▁▄█▂` |
| `/portfolio/misc` | 637 | 818 | 637 | 1134 | `▄▂█▁` |
| `/recent` | 716 | 766 | 601 | 1192 | `▁▃█▂` |
| `/roll/2023/First-Outing` | 698 | 760 | 570 | 1164 | `▁▄█▂` |
| `/work` | 380 | 412 | 314 | 699 | `▁▃█▂` |

## Assets, by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 3.3 | 1.2 | 0.7 | 3.3 | `▁▁▄█` |
| `image` | 3.8 | 1.8 | 1.4 | 3.8 | `▁▁▃█` |
| `preview` | 1.5 | 1.3 | 0.9 | 1.9 | `▃▁█▆` |
| `static` | 3.7 | 1.7 | 1.2 | 3.7 | `▁▁▄█` |
| `thumb` | 3.2 | 1.4 | 0.6 | 3.2 | `▁▁▅█` |

## Revalidation (304), by kind

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `face` | 2.9 | 1.1 | 0.6 | 2.9 | `▁▁▃█` |
| `image` | 1.2 | 0.8 | 0.4 | 1.2 | `▃▁▅▇` |
| `preview` | 1.8 | 1.0 | 0.5 | 1.8 | `▂▁▆█` |
| `thumb` | 3.0 | 1.2 | 0.5 | 3.0 | `▁▁▄█` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

