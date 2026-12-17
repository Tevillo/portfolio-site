# Load times

## Outliers

- `/all` (full page): 130 ms, over the 100 ms limit for feeling instant

Latest run 2026-12-17 17:22 UTC, version `6b240e56`. 6 runs since 2026-12-17.

All times are the server's own work, in milliseconds, with the network between the runner and the site taken out. **feel** is `ok` within 100 ms, the usual limit for a response to feel instant, and **slow** past it. **▲** marks a value well above its usual (over 1.25× and 20 ms above the median).

## Pages

The HTML alone.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 16 | ok | 16 | 15 | 326 | `█▁▁▁▁▁` |
| `/about` | 3.6 | ok | 6.5 | 3.6 | 323 | `█▁▁▁▁▁` |
| `/all` | 81 | ok | 80 | 78 | 81 | `▁▁▁▁▁▁` |
| `/nether` | 17 | ok | 6.7 | 3.4 | 17 | `▁▁▃▂▃█` |
| `/nether/Buy Guide` | 7.5 | ok | 7.4 | 6.8 | 8.0 | `▁▁▁▃▂▂` |
| `/nether/graph` | 14 | ok | 14 | 12 | 14 | `▂▁▁▃▂▂` |
| `/notify` | 1.8 | ok | 1.6 | 1.2 | 3.8 | `▁▁▂█▁▂` |
| `/people` | 1.7 | ok | 1.7 | 1.2 | 3.4 | `▂▁▄█▁▂` |
| `/people/Aden L` | 17 | ok | 17 | 16 | 19 | `▁▁▁▃▁▁` |
| `/people/Joel` | 14 | ok | 13 | 13 | 15 | `▁▁▁▃▁▁` |
| `/people/Seve` | 50 | ok | 42 | 37 | 50 | `▂▂▂▁▂▅` |
| `/portfolio/misc` | 31 | ok | 31 | 29 | 287 | `█▁▁▁▁▁` |
| `/portfolio/pastel` | 14 | ok | 14 | 13 | 282 | `█▁▁▁▁▁` |
| `/portfolio/wedding` | 15 | ok | 15 | 14 | 281 | `█▁▁▁▁▁` |
| `/recent` | 29 | ok | 29 | 24 | 29 | `▁▃▃▃▃▃` |
| `/robots.txt` | 0.0 | ok | 0.5 | 0.0 | 1.0 | `▄▅█▂▅▁` |
| `/roll/2023/First-Outing` | 4.0 | ok | 3.5 | 2.9 | 5.4 | `▃▁▂█▂▄` |
| `/roll/2025/outgoing/35mm/botanical_and_fun/positive` | 4.2 | ok | 3.7 | 3.3 | 5.0 | `▁▁▆▁▂▃` |
| `/roll/2026/zoo-with-fam` | 4.3 | ok | 4.2 | 3.6 | 6.7 | `▁▁▃█▁▂` |
| `/share` | 1.6 | ok | 1.5 | 1.2 | 3.6 | `▁▁▄█▁▂` |
| `/share/status` | 3.6 | ok | 3.6 | 3.4 | 4.5 | `▁▁▅▃▁▁` |
| `/sitemap.xml` | 65 | ok | 64 | 61 | 288 | `█▁▁▁▁▁` |
| `/version` | 8.1 | ok | 0.5 | 0.0 | 8.1 | `▁▁▁▃▁█` |
| `/work` | 16 | ok | 16 | 10 | 18 | `▁▆▇▆▆▆` |
| `/work/eliana-grad` | 35 | ok | 36 | 32 | 39 | `▁▂▂▃▂▂` |

## Full pages

The HTML and every file a browser loads with it, 6 at a time.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `/` | 64 | ok | 64 | 64 | 64 | `     ▁` |
| `/about` | 54 | ok | 54 | 54 | 54 | `     ▁` |
| `/all` | 130 | **slow** | 130 | 130 | 130 | `     ▁` |
| `/nether` | 64 | ok | 64 | 64 | 64 | `     ▁` |
| `/people` | 53 | ok | 53 | 53 | 53 | `     ▁` |
| `/people/Aden L` | 59 | ok | 59 | 59 | 59 | `     ▁` |
| `/portfolio/misc` | 73 | ok | 73 | 73 | 73 | `     ▁` |
| `/recent` | 80 | ok | 80 | 80 | 80 | `     ▁` |
| `/roll/2023/First-Outing` | 52 | ok | 52 | 52 | 52 | `     ▁` |
| `/work` | 57 | ok | 57 | 57 | 57 | `     ▁` |

## Images, by kind

A first fetch of each kind, median of the sampled files.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 1.3 | ok | 1.1 | 0.7 | 3.3 | `▁▁▄█▁▂` |
| `image` | 1.9 | ok | 1.8 | 1.4 | 3.8 | `▁▁▃█▂▂` |
| `preview` | 1.9 | ok | 1.3 | 0.9 | 1.9 | `▂▁█▆▂█` |
| `static` | 11 | ok | 1.8 | 1.2 | 11 | `▁▁▁▃▁█` |
| `thumb` | 1.2 | ok | 1.1 | 0.6 | 3.2 | `▁▁▅█▁▂` |

## Revalidation, by kind

A repeat fetch of a file the browser already has. Should be a quick 304.

| check | latest | feel | median | best | worst | trend |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| `face` | 1.0 | ok | 0.9 | 0.5 | 2.9 | `▁▁▄█▁▂` |
| `image` | 4.5 | ok | 0.8 | 0.4 | 4.5 | `▁▁▂▂▁█` |
| `preview` | 0.9 | ok | 0.9 | 0.5 | 1.8 | `▂▁▆█▃▃` |
| `thumb` | 0.9 | ok | 0.8 | 0.5 | 3.0 | `▁▁▄█▁▂` |

## Deploys seen

| first measured (UTC) | version |
| --- | --- |
| 2026-12-17 16:28 | `6b240251` |
| 2026-12-17 16:32 | `6b240e56` |

