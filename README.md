<p align="left">
  <a href="https://proxier.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/proxier-logo-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/proxier-logo-light.svg" />
      <img alt="Proxier" src="./assets/proxier-logo-light.svg" width="56" height="56" />
    </picture>
  </a>
</p>

# Proxier Benchmarks

Open, reproducible web data benchmarks, runner engines, tool adapters, methodology, and rolling daily datasets powering **[proxier.com](https://proxier.com)**.

## Live Benchmarks

| Benchmark | Directory | Live Leaderboard | Daily Data |
| --- | --- | --- | --- |
| **Open Scraping Benchmark** | [`benchmarks/open-scraping/`](./benchmarks/open-scraping/README.md) | [proxier.com/benchmarks/open-scraping](https://proxier.com/benchmarks/open-scraping) | [`benchmarks/open-scraping/results/daily/`](./benchmarks/open-scraping/results/daily/) |

## Open Scraping — Latest Results

<!-- open-scraping:results:start -->
Run of 2026-12-31 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 84.0% (126/150) | 16.4 | 1,009 |
| 2 | Clearcote | 79.3% (119/150) | 16.2 | 977 |
| 3 | Camoufox | 76.0% (114/150) | 16.5 | 1,563 |
| 4 | ShardBrowser | 74.7% (112/150) | 13.9 | 1,263 |
| 5 | Crawl4AI | 74.7% (112/150) | 15.4 | 845 |
| 6 | Patchright | 72.7% (109/150) | 14.5 | 727 |
| 7 | SeleniumBase (CDP Mode) | 70.0% (105/150) | 12.8 | 594 |
| 8 | CloakBrowser (0.6.5) | 70.0% (105/150) | 14.8 | 825 |
| 9 | Zendriver | 69.3% (104/150) | 11.9 | 633 |
| 10 | Chrome (control) | 67.3% (101/150) | 11.7 | 797 |
| 11 | Botasaurus | 66.7% (100/150) | 18.4 | 776 |
| 12 | Scrapling | 66.0% (99/150) | 18.4 | 1,091 |
| 13 | Playwright | 62.0% (93/150) | 12.7 | 705 |
| 14 | curl_cffi | 56.7% (85/150) | 1.7 | 71 |
| 15 | Crawlee | 56.0% (84/150) | 11.8 | 2,135 |
| 16 | Lightpanda | 55.3% (83/150) | 9.0 | 204 |
| 17 | wreq | 52.7% (79/150) | 1.9 | 28 |
| 18 | Firecrawl (Self-Hosted) | 44.0% (66/150) | 8.4 | 2,330 |
| 19 | Obscura | 44.0% (66/150) | 12.6 | 250 |
| 20 | Scrapy | 38.0% (57/150) | 2.2 | 184 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-31)](./benchmarks/open-scraping/results/daily/2026-12-31.json)
<!-- open-scraping:results:end -->

## Repository Structure

- [`benchmarks/open-scraping/`](./benchmarks/open-scraping/) — Daily scraping benchmark runner (Go engine, 20 isolated tool adapters, Tier 1 deterministic + optional Tier 2 semantic verdict engine, migrations, seeds, and rolling 30-day JSON snapshots).
- [`LICENSE`](./LICENSE) — MIT License covering benchmark source code.
- [`DATA-LICENSE`](./DATA-LICENSE) — CC BY 4.0 covering published benchmark datasets.

## Licensing & Attribution

- **Source code:** [MIT License](./LICENSE)
- **Published benchmark datasets:** [CC BY 4.0](./DATA-LICENSE)

If you cite, chart, or republish benchmark data from this repository, please include visible attribution and a link back to Proxier:

> Data source: [Proxier](https://proxier.com) (CC BY 4.0)
