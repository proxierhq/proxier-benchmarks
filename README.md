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
Run of 2026-12-18 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 79.3% (119/150) | 17.0 | 1,018 |
| 2 | ShardBrowser | 76.0% (114/150) | 14.0 | 1,285 |
| 3 | Clearcote | 76.0% (114/150) | 16.7 | 878 |
| 4 | Crawl4AI | 72.7% (109/150) | 15.7 | 802 |
| 5 | Patchright | 71.3% (107/150) | 13.0 | 707 |
| 6 | Zendriver | 68.7% (103/150) | 13.6 | 548 |
| 7 | CloakBrowser (0.6.5) | 68.7% (103/150) | 16.2 | 690 |
| 8 | Scrapling | 68.0% (102/150) | 20.5 | 994 |
| 9 | Chrome (control) | 67.3% (101/150) | 12.6 | 784 |
| 10 | SeleniumBase (CDP Mode) | 67.3% (101/150) | 13.8 | 583 |
| 11 | Botasaurus | 66.7% (100/150) | 17.7 | 786 |
| 12 | Crawlee | 62.7% (94/150) | 13.6 | 841 |
| 13 | Lightpanda | 62.0% (93/150) | 8.5 | 197 |
| 14 | Playwright | 61.3% (92/150) | 12.9 | 692 |
| 15 | curl_cffi | 56.7% (85/150) | 1.7 | 65 |
| 16 | wreq | 54.0% (81/150) | 1.9 | 27 |
| 17 | Obscura | 46.7% (70/150) | 12.8 | 236 |
| 18 | Firecrawl (Self-Hosted) | 44.7% (67/150) | 9.8 | 2,174 |
| 19 | Scrapy | 34.7% (52/150) | 2.2 | 154 |
| 20 | Camoufox | 0.0% (0/150) | — | — |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-18)](./benchmarks/open-scraping/results/daily/2026-12-18.json)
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
