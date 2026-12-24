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
Run of 2026-12-24 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Camoufox | 81.3% (122/150) | 16.6 | 1,550 |
| 2 | Invisible Playwright | 80.7% (121/150) | 16.6 | 993 |
| 3 | Clearcote | 76.0% (114/150) | 16.6 | 892 |
| 4 | ShardBrowser | 72.0% (108/150) | 13.3 | 1,258 |
| 5 | Crawl4AI | 70.7% (106/150) | 13.9 | 795 |
| 6 | Scrapling | 70.0% (105/150) | 18.2 | 1,057 |
| 7 | Zendriver | 69.3% (104/150) | 11.1 | 603 |
| 8 | Patchright | 69.3% (104/150) | 12.8 | 720 |
| 9 | SeleniumBase (CDP Mode) | 68.7% (103/150) | 13.2 | 575 |
| 10 | CloakBrowser (0.6.5) | 68.0% (102/150) | 15.1 | 753 |
| 11 | Chrome (control) | 66.7% (100/150) | 12.3 | 668 |
| 12 | Botasaurus | 65.3% (98/150) | 16.5 | 773 |
| 13 | Playwright | 62.7% (94/150) | 12.3 | 666 |
| 14 | Crawlee | 60.7% (91/150) | 11.6 | 2,181 |
| 15 | curl_cffi | 58.0% (87/150) | 1.6 | 71 |
| 16 | Lightpanda | 56.7% (85/150) | 8.4 | 199 |
| 17 | wreq | 53.3% (80/150) | 1.8 | 27 |
| 18 | Obscura | 47.3% (71/150) | 11.2 | 247 |
| 19 | Firecrawl (Self-Hosted) | 45.3% (68/150) | 8.8 | 2,285 |
| 20 | Scrapy | 34.7% (52/150) | 2.1 | 169 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-24)](./benchmarks/open-scraping/results/daily/2026-12-24.json)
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
