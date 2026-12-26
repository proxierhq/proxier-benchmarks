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
Run of 2026-12-26 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 84.0% (126/150) | 16.2 | 1,020 |
| 2 | Camoufox | 80.7% (121/150) | 16.2 | 1,569 |
| 3 | ShardBrowser | 74.0% (111/150) | 12.8 | 1,278 |
| 4 | Clearcote | 74.0% (111/150) | 15.7 | 928 |
| 5 | SeleniumBase (CDP Mode) | 71.3% (107/150) | 12.5 | 589 |
| 6 | CloakBrowser (0.6.5) | 71.3% (107/150) | 15.3 | 783 |
| 7 | Scrapling | 70.7% (106/150) | 17.0 | 1,074 |
| 8 | Patchright | 69.3% (104/150) | 12.5 | 725 |
| 9 | Zendriver | 68.7% (103/150) | 11.8 | 617 |
| 10 | Crawl4AI | 68.7% (103/150) | 14.3 | 804 |
| 11 | Chrome (control) | 65.3% (98/150) | 11.2 | 772 |
| 12 | Botasaurus | 64.7% (97/150) | 17.2 | 813 |
| 13 | Playwright | 62.0% (93/150) | 11.7 | 658 |
| 14 | curl_cffi | 58.7% (88/150) | 1.7 | 71 |
| 15 | Lightpanda | 58.7% (88/150) | 8.9 | 203 |
| 16 | Crawlee | 57.3% (86/150) | 11.0 | 1,388 |
| 17 | wreq | 52.7% (79/150) | 1.8 | 28 |
| 18 | Obscura | 47.3% (71/150) | 13.2 | 259 |
| 19 | Firecrawl (Self-Hosted) | 46.0% (69/150) | 9.2 | 2,287 |
| 20 | Scrapy | 36.7% (55/150) | 1.9 | 174 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-26)](./benchmarks/open-scraping/results/daily/2026-12-26.json)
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
