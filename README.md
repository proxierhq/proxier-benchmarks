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
Run of 2026-12-20 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 83.3% (125/150) | 16.7 | 1,048 |
| 2 | Camoufox | 80.0% (120/150) | 16.0 | 1,185 |
| 3 | ShardBrowser | 78.0% (117/150) | 14.2 | 1,311 |
| 4 | Clearcote | 77.3% (116/150) | 15.5 | 864 |
| 5 | Scrapling | 74.0% (111/150) | 22.3 | 1,014 |
| 6 | Patchright | 72.7% (109/150) | 13.7 | 698 |
| 7 | Crawl4AI | 72.7% (109/150) | 15.4 | 811 |
| 8 | Chrome (control) | 70.7% (106/150) | 12.3 | 838 |
| 9 | Zendriver | 70.0% (105/150) | 12.0 | 569 |
| 10 | CloakBrowser (0.6.5) | 69.3% (104/150) | 15.1 | 726 |
| 11 | SeleniumBase (CDP Mode) | 67.3% (101/150) | 13.9 | 595 |
| 12 | Crawlee | 66.7% (100/150) | 11.6 | 804 |
| 13 | Lightpanda | 65.3% (98/150) | 8.5 | 204 |
| 14 | Botasaurus | 65.3% (98/150) | 17.8 | 810 |
| 15 | Playwright | 62.7% (94/150) | 11.8 | 701 |
| 16 | curl_cffi | 60.0% (90/150) | 1.7 | 65 |
| 17 | wreq | 54.7% (82/150) | 1.7 | 28 |
| 18 | Obscura | 48.7% (73/150) | 10.9 | 230 |
| 19 | Firecrawl (Self-Hosted) | 44.0% (66/150) | 8.5 | 2,218 |
| 20 | Scrapy | 35.3% (53/150) | 2.3 | 168 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-20)](./benchmarks/open-scraping/results/daily/2026-12-20.json)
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
