# Load times

## Outliers

- `/all` (full page): 138 ms, over the 100 ms limit for feeling instant

Latest run 2026-12-17 17:39 UTC, version `6b240e56`. 7 runs since 2026-12-17.

All times are the server's own work, in milliseconds, with the network between the runner and the site taken out. **feel** is `ok` within 100 ms, the usual limit for a response to feel instant, and **slow** past it. **▲** marks a value well above its usual (over 1.25× and 20 ms above the median).

## Pages

The HTML alone.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 14 | ok | 16 | 14 | 326 | `█▁▁▁▁▁▁` |
| `/about` | 15 | ok | 7.1 | 3.6 | 323 | `█▁▁▁▁▁▁` |
| `/all` | 78 | ok | 80 | 78 | 81 | `▁▁▁▁▁▁▁` |
| `/nether` | 6.5 | ok | 6.5 | 3.4 | 17 | `▁▁▃▂▃█▂` |
| `/nether/Buy Guide` | 7.4 | ok | 7.4 | 6.8 | 8.0 | `▁▁▁▃▂▂▂` |
| `/nether/graph` | 11 | ok | 14 | 11 | 14 | `▃▁▂▄▃▃▁` |
| `/notify` | 2.1 | ok | 1.8 | 1.2 | 3.8 | `▁▁▂█▁▂▃` |
| `/people` | 0.0 | ok | 1.6 | 0.0 | 3.4 | `▄▃▅█▄▅▁` |
| `/people/Aden L` | 17 | ok | 17 | 16 | 19 | `▁▁▁▃▁▁▁` |
| `/people/Joel` | 21 | ok | 14 | 13 | 21 | `▁▁▁▂▁▁▇` |
| `/people/Seve` | 37 | ok | 41 | 37 | 50 | `▂▂▂▁▂▅▁` |
| `/portfolio/misc` | 38 | ok | 32 | 29 | 287 | `█▁▁▁▁▁▁` |
| `/portfolio/pastel` | 13 | ok | 14 | 13 | 282 | `█▁▁▁▁▁▁` |
| `/portfolio/wedding` | 14 | ok | 15 | 14 | 281 | `█▁▁▁▁▁▁` |
| `/recent` | 29 | ok | 29 | 24 | 29 | `▁▃▃▃▃▃▃` |
| `/robots.txt` | 0.0 | ok | 0.4 | 0.0 | 1.0 | `▄▅█▂▅▁▁` |
| `/roll/2023/First-Outing` | 13 | ok | 3.6 | 2.9 | 13 | `▁▁▁▃▁▁█` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 4.2 | ok | 3.7 | 3.3 | 5.0 | `▁▁▆▁▂▃▃` |
| `/roll/2026/zoo-with-fam` | 3.9 | ok | 4.0 | 3.6 | 6.7 | `▁▁▃█▁▂▁` |
| `/share` | 9.3 | ok | 1.6 | 1.2 | 9.3 | `▁▁▂▃▁▁█` |
| `/share/status` | 3.7 | ok | 3.6 | 3.4 | 4.5 | `▁▁▅▃▁▁▂` |
| `/sitemap.xml` | 18 | ok | 63 | 18 | 288 | `█▂▂▂▂▂▁` |
| `/version` | 0.0 | ok | 0.1 | 0.0 | 8.1 | `▁▁▁▃▁█▁` |
| `/work` | 16 | ok | 16 | 10 | 18 | `▁▆▇▆▆▆▆` |
| `/work/eliana-grad` | 35 | ok | 36 | 32 | 39 | `▁▂▂▃▂▂▂` |

## Full pages

The HTML and every file a browser loads with it, 6 at a time.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 57 | ok | 61 | 57 | 64 | `     ▂▁` |
| `/about` | 68 | ok | 61 | 54 | 68 | `     ▁▄` |
| `/all` | 138 | **slow** | 134 | 130 | 138 | `     ▁▁` |
| `/nether` | 59 | ok | 61 | 59 | 64 | `     ▂▁` |
| `/people` | 50 | ok | 51 | 50 | 53 | `     ▁▁` |
| `/people/Aden L` | 73 | ok | 66 | 59 | 73 | `     ▁▃` |
| `/portfolio/misc` | 94 | ok | 84 | 73 | 94 | `     ▁▄` |
| `/recent` | 81 | ok | 81 | 80 | 81 | `     ▁▁` |
| `/roll/2023/First-Outing` | 54 | ok | 53 | 52 | 54 | `     ▁▁` |
| `/work` | 65 | ok | 61 | 57 | 65 | `     ▁▂` |

## Images, by kind

A first fetch of each kind, median of the sampled files.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 1.3 | ok | 1.3 | 0.7 | 3.3 | `▁▁▄█▁▂▂` |
| `image` | 1.6 | ok | 1.8 | 1.4 | 3.8 | `▁▁▃█▂▂▁` |
| `preview` | 1.6 | ok | 1.5 | 0.9 | 1.9 | `▂▁█▆▂█▆` |
| `static` | 4.9 | ok | 2.2 | 1.2 | 11 | `▁▁▁▃▁█▄` |
| `thumb` | 4.6 | ok | 1.2 | 0.6 | 4.6 | `▁▁▃▆▁▂█` |

## Revalidation, by kind

A repeat fetch of a file the browser already has. Should be a quick 304.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 0.6 | ok | 0.8 | 0.5 | 2.9 | `▁▁▄█▁▂▁` |
| `image` | 0.3 | ok | 0.6 | 0.3 | 4.5 | `▁▁▂▂▁█▁` |
| `preview` | 0.6 | ok | 0.8 | 0.5 | 1.8 | `▂▁▆█▃▃▁` |
| `thumb` | 0.7 | ok | 0.7 | 0.5 | 3.0 | `▁▁▄█▁▂▁` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

