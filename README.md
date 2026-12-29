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
Run of 2026-12-29 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 82.7% (124/150) | 16.5 | 989 |
| 2 | Camoufox | 82.7% (124/150) | 16.7 | 1,589 |
| 3 | ShardBrowser | 75.3% (113/150) | 12.9 | 1,288 |
| 4 | Clearcote | 74.7% (112/150) | 15.8 | 961 |
| 5 | Patchright | 72.0% (108/150) | 13.5 | 715 |
| 6 | Crawl4AI | 71.3% (107/150) | 15.0 | 804 |
| 7 | Scrapling | 70.7% (106/150) | 18.5 | 1,055 |
| 8 | Zendriver | 68.7% (103/150) | 12.6 | 628 |
| 9 | Chrome (control) | 68.0% (102/150) | 11.6 | 747 |
| 10 | SeleniumBase (CDP Mode) | 68.0% (102/150) | 13.4 | 614 |
| 11 | CloakBrowser (0.6.5) | 68.0% (102/150) | 14.6 | 819 |
| 12 | Crawlee | 66.0% (99/150) | 11.6 | 1,546 |
| 13 | Botasaurus | 66.0% (99/150) | 18.4 | 799 |
| 14 | Playwright | 63.3% (95/150) | 12.6 | 685 |
| 15 | curl_cffi | 58.7% (88/150) | 1.8 | 71 |
| 16 | Lightpanda | 57.3% (86/150) | 8.7 | 202 |
| 17 | wreq | 54.7% (82/150) | 1.6 | 28 |
| 18 | Firecrawl (Self-Hosted) | 48.7% (73/150) | 9.1 | 2,206 |
| 19 | Obscura | 44.7% (67/150) | 11.9 | 256 |
| 20 | Scrapy | 36.7% (55/150) | 2.0 | 184 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-29)](./benchmarks/open-scraping/results/daily/2026-12-29.json)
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
