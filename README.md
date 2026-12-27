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
Run of 2026-12-27 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 84.7% (127/150) | 16.6 | 1,014 |
| 2 | Camoufox | 82.7% (124/150) | 16.5 | 1,586 |
| 3 | Clearcote | 79.3% (119/150) | 16.1 | 905 |
| 4 | ShardBrowser | 74.0% (111/150) | 14.1 | 1,273 |
| 5 | Crawl4AI | 73.3% (110/150) | 15.8 | 795 |
| 6 | Patchright | 72.7% (109/150) | 13.1 | 730 |
| 7 | SeleniumBase (CDP Mode) | 69.3% (104/150) | 14.9 | 582 |
| 8 | CloakBrowser (0.6.5) | 69.3% (104/150) | 15.8 | 794 |
| 9 | Scrapling | 68.7% (103/150) | 17.2 | 1,100 |
| 10 | Chrome (control) | 68.0% (102/150) | 13.2 | 689 |
| 11 | Botasaurus | 66.7% (100/150) | 18.3 | 778 |
| 12 | Zendriver | 66.0% (99/150) | 12.2 | 612 |
| 13 | Playwright | 62.7% (94/150) | 13.7 | 673 |
| 14 | Lightpanda | 62.0% (93/150) | 8.4 | 206 |
| 15 | Crawlee | 60.0% (90/150) | 13.2 | 1,645 |
| 16 | curl_cffi | 54.7% (82/150) | 1.7 | 71 |
| 17 | wreq | 54.7% (82/150) | 1.8 | 28 |
| 18 | Obscura | 48.0% (72/150) | 12.6 | 253 |
| 19 | Firecrawl (Self-Hosted) | 46.7% (70/150) | 9.0 | 2,277 |
| 20 | Scrapy | 38.0% (57/150) | 2.2 | 175 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-27)](./benchmarks/open-scraping/results/daily/2026-12-27.json)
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
