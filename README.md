# Load times

## Outliers

- `/all` (full page): 125 ms, over the 100 ms limit for feeling instant

Latest run 2026-12-17 17:59 UTC, version `6b2422aa`. 9 runs since 2026-12-17.

All times are the server's own work, in milliseconds, with the network between the runner and the site taken out. **feel** is `ok` within 100 ms, the usual limit for a response to feel instant, and **slow** past it. **▲** marks a value well above its usual (over 1.25× and 20 ms above the median).

## Pages

The HTML alone.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 15 | ok | 15 | 14 | 326 | `█▁▁▁▁▁▁▁▁` |
| `/about` | 4.4 | ok | 5.8 | 3.4 | 323 | `█▁▁▁▁▁▁▁▁` |
| `/all` | 86 | ok | 80 | 78 | 86 | `▁▁▁▁▁▁▁▁▂` |
| `/nether` | 5.4 | ok | 6.5 | 3.4 | 17 | `▁▁▃▂▃█▂▃▂` |
| `/nether/Buy Guide` | 6.4 | ok | 7.4 | 6.4 | 8.0 | `▁▂▂▄▃▃▃▄▁` |
| `/nether/graph` | 13 | ok | 13 | 11 | 14 | `▃▁▂▄▃▃▁▃▃` |
| `/notify` | 1.5 | ok | 1.8 | 1.2 | 3.8 | `▁▁▂█▁▂▃▂▁` |
| `/people` | 1.4 | ok | 1.6 | 0.0 | 3.4 | `▄▃▅█▄▅▁▄▄` |
| `/people/Aden L` | 16 | ok | 17 | 16 | 19 | `▁▁▁▃▁▂▁▁▁` |
| `/people/Joel` | 13 | ok | 13 | 13 | 21 | `▁▁▂▃▁▁▇▁▁` |
| `/people/Seve` | 40 | ok | 40 | 37 | 50 | `▂▂▂▁▂▅▁▂▂` |
| `/portfolio/misc` | 30 | ok | 31 | 29 | 287 | `█▁▁▁▁▁▁▁▁` |
| `/portfolio/pastel` | 14 | ok | 14 | 13 | 282 | `█▁▁▁▁▁▁▁▁` |
| `/portfolio/wedding` | 14 | ok | 14 | 14 | 281 | `█▁▁▁▁▁▁▁▁` |
| `/recent` | 28 | ok | 29 | 24 | 29 | `▁▃▃▃▃▃▃▃▃` |
| `/robots.txt` | 0.2 | ok | 0.2 | 0.0 | 1.0 | `▄▅█▂▅▁▁▂▂` |
| `/roll/2023/First-Outing` | 1.4 | ok | 3.4 | 1.4 | 13 | `▂▂▂▃▂▂█▂▁` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 3.1 | ok | 3.7 | 3.1 | 5.0 | `▁▂▆▂▂▄▄▃▁` |
| `/roll/2026/zoo-with-fam` | 3.6 | ok | 4.0 | 3.6 | 6.7 | `▁▂▃█▁▂▁▂▁` |
| `/share` | 1.0 | ok | 1.4 | 1.0 | 9.3 | `▁▁▂▃▁▁█▁▁` |
| `/share/status` | 2.9 | ok | 3.5 | 2.9 | 4.5 | `▃▃▆▄▂▃▄▂▁` |
| `/sitemap.xml` | 65 | ok | 63 | 18 | 288 | `█▂▂▂▂▂▁▂▂` |
| `/version` | 0.0 | ok | 0.0 | 0.0 | 8.1 | `▁▁▁▃▁█▁▁▁` |
| `/work` | 13 | ok | 16 | 10 | 18 | `▁▆▇▆▆▆▆▆▃` |
| `/work/eliana-grad` | 33 | ok | 35 | 32 | 39 | `▁▂▂▃▂▂▂▂▁` |

## Full pages

The HTML and every file a browser loads with it, 6 at a time.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 54 | ok | 59 | 54 | 64 | `     ▃▁▂▁` |
| `/about` | 15 | ok | 37 | 15 | 68 | `     ▆█▁▁` |
| `/all` | 125 | **slow** | 128 | 119 | 138 | `     ▂▃▁▁` |
| `/nether` | 47 | ok | 53 | 47 | 64 | `     ▅▃▁▁` |
| `/people` | 42 | ok | 47 | 42 | 53 | `     ▄▃▁▁` |
| `/people/Aden L` | 58 | ok | 59 | 58 | 73 | `     ▁▄▁▁` |
| `/portfolio/misc` | 72 | ok | 77 | 72 | 94 | `     ▁▄▂▁` |
| `/recent` | 71 | ok | 76 | 71 | 81 | `     ▂▃▁▁` |
| `/roll/2023/First-Outing` | 44 | ok | 49 | 44 | 54 | `     ▃▃▁▁` |
| `/work` | 54 | ok | 58 | 54 | 65 | `     ▁▃▂▁` |

## Images, by kind

A first fetch of each kind, median of the sampled files.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 0.8 | ok | 1.0 | 0.7 | 3.3 | `▁▁▄█▁▂▂▁▁` |
| `image` | 1.3 | ok | 1.8 | 1.3 | 3.8 | `▁▁▃█▂▂▁▂▁` |
| `preview` | 1.0 | ok | 1.2 | 0.9 | 1.9 | `▂▁█▆▂█▆▃▁` |
| `static` | 1.2 | ok | 1.9 | 1.2 | 11 | `▁▁▁▃▁█▄▁▁` |
| `thumb` | 0.8 | ok | 1.1 | 0.6 | 4.6 | `▁▁▃▆▁▂█▁▁` |

## Revalidation, by kind

A repeat fetch of a file the browser already has. Should be a quick 304.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 0.3 | ok | 0.8 | 0.3 | 2.9 | `▂▁▄█▁▃▂▄▁` |
| `image` | 0.4 | ok | 0.6 | 0.3 | 4.5 | `▁▁▂▂▁█▁▁▁` |
| `preview` | 0.6 | ok | 0.8 | 0.5 | 1.8 | `▂▁▆█▃▃▁▄▁` |
| `thumb` | 0.4 | ok | 0.7 | 0.4 | 3.0 | `▁▁▅█▁▂▁▂▁` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |
| 2026-12-17 17:44 | `6b241dc3` |
| 2026-12-17 17:59 | `6b2422aa` |

