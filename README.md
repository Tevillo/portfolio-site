# Load times

5 runs against https://paulborrego.com, 2026-12-17 16:28 to 2026-12-17 17:18 UTC. Written by `perf/loadtimes.py report --markdown`; the raw runs are `history.jsonl` beside this file.

Milliseconds. Pages, assets and revalidation are the handler's own work: time to first byte minus the run's network round trip, measured on `/version`, which does no work. Page loads are wall time for the HTML and everything it loads. **feel** is `ok` when the latest value is within 100 ms of handler work, the usual limit for a response to feel instant, and **slow** past it (pages, assets and revalidation; page loads are not judged). **▲** marks a latest value well above the median (more than 1.25× and 20 ms).

## Network

The round trip between the runner and the site, from `/version`. It is taken out of every page, asset and revalidation figure below, but full page loads pay it once per connection and request, so when it rises they rise with it while the site itself has not changed.

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| round trip | 39 | 39 | 26 | 59 | `▁▄█▂▄` |

## Pages

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 15 | ok | 16 | 15 | 326 | `█▁▁▁▁` |
| `/about` | 3.9 | ok | 7.1 | 3.9 | 323 | `█▁▁▁▁` |
| `/all` | 81 | ok | 80 | 78 | 81 | `▁▁▁▁▁` |
| `/nether` | 7.5 | ok | 6.2 | 3.4 | 7.5 | `▁▃█▆█` |
| `/nether/Buy Guide` | 7.5 | ok | 7.3 | 6.8 | 8.0 | `▁▁▁▃▂` |
| `/nether/graph` | 14 | ok | 14 | 12 | 14 | `▂▁▁▃▂` |
| `/notify` | 1.4 | ok | 1.4 | 1.2 | 3.8 | `▁▁▂█▁` |
| `/people` | 1.4 | ok | 1.6 | 1.2 | 3.4 | `▂▁▄█▁` |
| `/people/Aden L` | 17 | ok | 17 | 16 | 19 | `▁▁▁▃▁` |
| `/people/Joel` | 13 | ok | 13 | 13 | 15 | `▁▁▁▃▁` |
| `/people/Seve` | 41 | ok | 41 | 37 | 42 | `▂▂▂▁▂` |
| `/portfolio/misc` | 30 | ok | 32 | 29 | 287 | `█▁▁▁▁` |
| `/portfolio/pastel` | 13 | ok | 15 | 13 | 282 | `█▁▁▁▁` |
| `/portfolio/wedding` | 14 | ok | 15 | 14 | 281 | `█▁▁▁▁` |
| `/recent` | 28 | ok | 29 | 24 | 29 | `▁▃▃▃▃` |
| `/robots.txt` | 0.5 | ok | 0.5 | 0.2 | 1.0 | `▂▃▇▁▃` |
| `/roll/2023/First-Outing` | 3.4 | ok | 3.4 | 2.9 | 5.4 | `▃▁▂█▂` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 3.7 | ok | 3.6 | 3.3 | 5.0 | `▁▁▆▁▂` |
| `/roll/2026/zoo-with-fam` | 3.6 | ok | 4.0 | 3.6 | 6.7 | `▁▁▃█▁` |
| `/share` | 1.4 | ok | 1.4 | 1.2 | 3.6 | `▁▁▄█▁` |
| `/share/status` | 3.4 | ok | 3.5 | 3.4 | 4.5 | `▁▁▅▃▁` |
| `/sitemap.xml` | 61 | ok | 63 | 61 | 288 | `█▁▁▁▁` |
| `/version` | 0.1 | ok | 0.1 | 0.0 | 2.7 | `▁▁▃█▁` |
| `/work` | 16 | ok | 16 | 10 | 18 | `▁▆▇▆▆` |
| `/work/eliana-grad` | 36 | ok | 36 | 32 | 39 | `▁▂▂▃▂` |

## Full page loads

| check | latest | median | best | worst | trend |
| --- | ---: | ---: | ---: | ---: | --- |
| `/` | 659 | 659 | 550 | 938 | `▅▂▇▁▂` |
| `/about` | 395 | 464 | 359 | 661 | `█▃▇▁▁` |
| `/all` | 961 | 953 | 734 | 1334 | `▁▃█▂▃` |
| `/nether` | 328 | 324 | 252 | 491 | `▁▃█▂▃` |
| `/people` | 648 | 648 | 462 | 939 | `▁▄█▂▄` |
| `/people/Aden L` | 799 | 799 | 579 | 1153 | `▁▄█▂▄` |
| `/portfolio/misc` | 757 | 757 | 637 | 1134 | `▄▂█▁▂` |
| `/recent` | 811 | 811 | 601 | 1192 | `▁▃█▂▃` |
| `/roll/2023/First-Outing` | 813 | 813 | 570 | 1164 | `▁▄█▂▄` |
| `/work` | 444 | 444 | 314 | 699 | `▁▃█▂▃` |

## Assets, by kind

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 0.9 | ok | 0.9 | 0.7 | 3.3 | `▁▁▄█▁` |
| `image` | 1.8 | ok | 1.8 | 1.4 | 3.8 | `▁▁▃█▂` |
| `preview` | 1.1 | ok | 1.1 | 0.9 | 1.9 | `▃▁█▆▂` |
| `static` | 1.3 | ok | 1.3 | 1.2 | 3.7 | `▁▁▄█▁` |
| `thumb` | 0.9 | ok | 0.9 | 0.6 | 3.2 | `▁▁▅█▁` |

## Revalidation (304), by kind

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 0.5 | ok | 0.8 | 0.5 | 2.9 | `▁▁▄█▁` |
| `image` | 0.4 | ok | 0.6 | 0.4 | 1.2 | `▃▁▅▇▁` |
| `preview` | 0.8 | ok | 0.8 | 0.5 | 1.8 | `▂▁▆█▃` |
| `thumb` | 0.6 | ok | 0.7 | 0.5 | 3.0 | `▁▁▄█▁` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

