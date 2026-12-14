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
Run of 2026-12-14 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 81.3% (122/150) | 17.2 | 1,045 |
| 2 | Camoufox | 78.0% (117/150) | 16.1 | 1,172 |
| 3 | Clearcote | 76.7% (115/150) | 16.4 | 817 |
| 4 | ShardBrowser | 75.3% (113/150) | 13.5 | 1,286 |
| 5 | Crawl4AI | 73.3% (110/150) | 15.4 | 781 |
| 6 | Chrome (control) | 72.0% (108/150) | 13.6 | 608 |
| 7 | Zendriver | 70.7% (106/150) | 12.4 | 520 |
| 8 | Patchright | 69.3% (104/150) | 13.5 | 679 |
| 9 | Scrapling | 68.7% (103/150) | 22.0 | 983 |
| 10 | CloakBrowser (0.6.5) | 68.0% (102/150) | 14.8 | 636 |
| 11 | SeleniumBase (UC Mode) | 67.3% (101/150) | 15.7 | 622 |
| 12 | Botasaurus | 63.3% (95/150) | 17.6 | 777 |
| 13 | Playwright | 60.7% (91/150) | 12.8 | 623 |
| 14 | Crawlee | 60.0% (90/150) | 13.0 | 713 |
| 15 | Lightpanda | 58.7% (88/150) | 9.0 | 197 |
| 16 | curl_cffi | 56.0% (84/150) | 2.2 | 41 |
| 17 | wreq | 53.3% (80/150) | 1.8 | 19 |
| 18 | Obscura | 48.0% (72/150) | 13.6 | 232 |
| 19 | Firecrawl (Self-Hosted) | 44.7% (67/150) | 9.8 | 2,157 |
| 20 | Scrapy | 36.0% (54/150) | 2.2 | 113 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-14)](./benchmarks/open-scraping/results/daily/2026-12-14.json)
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
