# Load times

## Outliers

- `/all` (full page): 119 ms, over the 100 ms limit for feeling instant

Latest run 2026-12-17 17:44 UTC, version `6b241dc3`. 8 runs since 2026-12-17.

All times are the server's own work, in milliseconds, with the network between the runner and the site taken out. **feel** is `ok` within 100 ms, the usual limit for a response to feel instant, and **slow** past it. **▲** marks a value well above its usual (over 1.25× and 20 ms above the median).

## Pages

The HTML alone.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 15 | ok | 16 | 14 | 326 | `█▁▁▁▁▁▁▁` |
| `/about` | 3.4 | ok | 6.5 | 3.4 | 323 | `█▁▁▁▁▁▁▁` |
| `/all` | 81 | ok | 80 | 78 | 81 | `▁▁▁▁▁▁▁▁` |
| `/nether` | 7.4 | ok | 6.9 | 3.4 | 17 | `▁▁▃▂▃█▂▃` |
| `/nether/Buy Guide` | 8.0 | ok | 7.4 | 6.8 | 8.0 | `▁▁▁▃▂▂▂▃` |
| `/nether/graph` | 13 | ok | 13 | 11 | 14 | `▃▁▂▄▃▃▁▃` |
| `/notify` | 1.9 | ok | 1.8 | 1.2 | 3.8 | `▁▁▂█▁▂▃▂` |
| `/people` | 1.6 | ok | 1.6 | 0.0 | 3.4 | `▄▃▅█▄▅▁▄` |
| `/people/Aden L` | 17 | ok | 17 | 16 | 19 | `▁▁▁▃▁▁▁▁` |
| `/people/Joel` | 13 | ok | 13 | 13 | 21 | `▁▁▁▂▁▁▇▁` |
| `/people/Seve` | 40 | ok | 41 | 37 | 50 | `▂▂▂▁▂▅▁▂` |
| `/portfolio/misc` | 30 | ok | 31 | 29 | 287 | `█▁▁▁▁▁▁▁` |
| `/portfolio/pastel` | 14 | ok | 14 | 13 | 282 | `█▁▁▁▁▁▁▁` |
| `/portfolio/wedding` | 14 | ok | 14 | 14 | 281 | `█▁▁▁▁▁▁▁` |
| `/recent` | 29 | ok | 29 | 24 | 29 | `▁▃▃▃▃▃▃▃` |
| `/robots.txt` | 0.2 | ok | 0.3 | 0.0 | 1.0 | `▄▅█▂▅▁▁▂` |
| `/roll/2023/First-Outing` | 3.4 | ok | 3.5 | 2.9 | 13 | `▁▁▁▃▁▁█▁` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 3.9 | ok | 3.8 | 3.3 | 5.0 | `▁▁▆▁▂▃▃▂` |
| `/roll/2026/zoo-with-fam` | 4.3 | ok | 4.2 | 3.6 | 6.7 | `▁▁▃█▁▂▁▂` |
| `/share` | 1.1 | ok | 1.5 | 1.1 | 9.3 | `▁▁▂▃▁▁█▁` |
| `/share/status` | 3.4 | ok | 3.6 | 3.4 | 4.5 | `▁▁▅▃▁▁▂▁` |
| `/sitemap.xml` | 62 | ok | 63 | 18 | 288 | `█▂▂▂▂▂▁▂` |
| `/version` | 0.0 | ok | 0.0 | 0.0 | 8.1 | `▁▁▁▃▁█▁▁` |
| `/work` | 16 | ok | 16 | 10 | 18 | `▁▆▇▆▆▆▆▆` |
| `/work/eliana-grad` | 35 | ok | 35 | 32 | 39 | `▁▂▂▃▂▂▂▂` |

## Full pages

The HTML and every file a browser loads with it, 6 at a time.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 60 | ok | 60 | 57 | 64 | `     ▂▁▁` |
| `/about` | 20 | ok | 54 | 20 | 68 | `     ▆█▁` |
| `/all` | 119 | **slow** | 130 | 119 | 138 | `     ▂▃▁` |
| `/nether` | 47 | ok | 59 | 47 | 64 | `     ▅▃▁` |
| `/people` | 44 | ok | 50 | 44 | 53 | `     ▃▃▁` |
| `/people/Aden L` | 59 | ok | 59 | 59 | 73 | `     ▁▄▁` |
| `/portfolio/misc` | 81 | ok | 81 | 73 | 94 | `     ▁▄▂` |
| `/recent` | 72 | ok | 80 | 72 | 81 | `     ▂▂▁` |
| `/roll/2023/First-Outing` | 46 | ok | 52 | 46 | 54 | `     ▃▃▁` |
| `/work` | 58 | ok | 58 | 57 | 65 | `     ▁▂▁` |

## Images, by kind

A first fetch of each kind, median of the sampled files.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 1.0 | ok | 1.1 | 0.7 | 3.3 | `▁▁▄█▁▂▂▁` |
| `image` | 1.9 | ok | 1.8 | 1.4 | 3.8 | `▁▁▃█▂▂▁▂` |
| `preview` | 1.2 | ok | 1.4 | 0.9 | 1.9 | `▂▁█▆▂█▆▃` |
| `static` | 1.9 | ok | 2.0 | 1.2 | 11 | `▁▁▁▃▁█▄▁` |
| `thumb` | 1.1 | ok | 1.1 | 0.6 | 4.6 | `▁▁▃▆▁▂█▁` |

## Revalidation, by kind

A repeat fetch of a file the browser already has. Should be a quick 304.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 1.3 | ok | 0.9 | 0.5 | 2.9 | `▁▁▄█▁▂▁▃` |
| `image` | 0.7 | ok | 0.6 | 0.3 | 4.5 | `▁▁▂▂▁█▁▁` |
| `preview` | 1.1 | ok | 0.9 | 0.5 | 1.8 | `▂▁▆█▃▃▁▄` |
| `thumb` | 1.0 | ok | 0.8 | 0.5 | 3.0 | `▁▁▄█▁▂▁▂` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |
| 2026-12-17 17:44 | `6b241dc3` |

