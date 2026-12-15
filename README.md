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
Run of 2026-12-15 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 82.7% (124/150) | 17.5 | 994 |
| 2 | Clearcote | 80.0% (120/150) | 16.2 | 825 |
| 3 | ShardBrowser | 77.3% (116/150) | 14.7 | 1,286 |
| 4 | Camoufox | 77.3% (116/150) | 16.2 | 1,163 |
| 5 | Chrome (control) | 71.3% (107/150) | 12.3 | 654 |
| 6 | Patchright | 71.3% (107/150) | 15.2 | 694 |
| 7 | SeleniumBase (UC Mode) | 71.3% (107/150) | 17.0 | 636 |
| 8 | Scrapling | 70.7% (106/150) | 21.1 | 1,003 |
| 9 | Crawl4AI | 70.0% (105/150) | 15.1 | 818 |
| 10 | Zendriver | 69.3% (104/150) | 12.8 | 537 |
| 11 | CloakBrowser (0.6.5) | 69.3% (104/150) | 14.3 | 658 |
| 12 | Botasaurus | 65.3% (98/150) | 19.5 | 785 |
| 13 | Playwright | 64.0% (96/150) | 13.0 | 651 |
| 14 | Lightpanda | 63.3% (95/150) | 8.9 | 199 |
| 15 | Crawlee | 62.7% (94/150) | 12.9 | 716 |
| 16 | curl_cffi | 58.0% (87/150) | 1.9 | 40 |
| 17 | wreq | 54.0% (81/150) | 1.8 | 20 |
| 18 | Firecrawl (Self-Hosted) | 46.7% (70/150) | 8.7 | 2,193 |
| 19 | Obscura | 44.0% (66/150) | 10.6 | 229 |
| 20 | Scrapy | 38.0% (57/150) | 2.3 | 115 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-15)](./benchmarks/open-scraping/results/daily/2026-12-15.json)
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
