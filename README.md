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
Run of 2026-12-21 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 85.3% (128/150) | 17.4 | 1,023 |
| 2 | Camoufox | 79.3% (119/150) | 16.2 | 1,176 |
| 3 | Patchright | 76.7% (115/150) | 13.9 | 710 |
| 4 | Clearcote | 76.7% (115/150) | 16.3 | 860 |
| 5 | ShardBrowser | 74.7% (112/150) | 14.4 | 1,307 |
| 6 | Crawl4AI | 74.0% (111/150) | 15.5 | 820 |
| 7 | Scrapling | 74.0% (111/150) | 20.8 | 1,013 |
| 8 | SeleniumBase (CDP Mode) | 72.0% (108/150) | 14.8 | 596 |
| 9 | Zendriver | 71.3% (107/150) | 11.4 | 571 |
| 10 | CloakBrowser (0.6.5) | 70.0% (105/150) | 14.1 | 723 |
| 11 | Crawlee | 68.7% (103/150) | 11.5 | 795 |
| 12 | Botasaurus | 66.7% (100/150) | 17.4 | 802 |
| 13 | Lightpanda | 65.3% (98/150) | 8.4 | 194 |
| 14 | Chrome (control) | 64.7% (97/150) | 12.5 | 896 |
| 15 | Playwright | 62.7% (94/150) | 13.5 | 695 |
| 16 | curl_cffi | 58.0% (87/150) | 1.7 | 66 |
| 17 | wreq | 56.7% (85/150) | 1.8 | 28 |
| 18 | Obscura | 53.3% (80/150) | 13.2 | 252 |
| 19 | Firecrawl (Self-Hosted) | 48.0% (72/150) | 9.7 | 2,254 |
| 20 | Scrapy | 36.7% (55/150) | 2.2 | 168 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-21)](./benchmarks/open-scraping/results/daily/2026-12-21.json)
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
