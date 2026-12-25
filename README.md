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
Run of 2026-12-25 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 84.0% (126/150) | 16.1 | 1,004 |
| 2 | Camoufox | 82.0% (123/150) | 16.1 | 1,571 |
| 3 | ShardBrowser | 75.3% (113/150) | 14.0 | 1,277 |
| 4 | Patchright | 74.0% (111/150) | 13.8 | 727 |
| 5 | Clearcote | 74.0% (111/150) | 15.7 | 914 |
| 6 | Crawl4AI | 72.0% (108/150) | 15.4 | 817 |
| 7 | Zendriver | 71.3% (107/150) | 11.9 | 606 |
| 8 | SeleniumBase (CDP Mode) | 71.3% (107/150) | 13.4 | 591 |
| 9 | Scrapling | 71.3% (107/150) | 17.2 | 1,137 |
| 10 | CloakBrowser (0.6.5) | 70.7% (106/150) | 14.5 | 764 |
| 11 | Crawlee | 68.0% (102/150) | 12.9 | 1,915 |
| 12 | Botasaurus | 68.0% (102/150) | 18.7 | 785 |
| 13 | Chrome (control) | 66.0% (99/150) | 12.0 | 734 |
| 14 | Playwright | 62.7% (94/150) | 12.8 | 662 |
| 15 | curl_cffi | 56.0% (84/150) | 1.9 | 71 |
| 16 | Lightpanda | 56.0% (84/150) | 8.3 | 220 |
| 17 | wreq | 54.7% (82/150) | 1.7 | 28 |
| 18 | Obscura | 44.0% (66/150) | 11.5 | 244 |
| 19 | Firecrawl (Self-Hosted) | 42.0% (63/150) | 9.2 | 2,324 |
| 20 | Scrapy | 38.0% (57/150) | 2.2 | 169 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-25)](./benchmarks/open-scraping/results/daily/2026-12-25.json)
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
