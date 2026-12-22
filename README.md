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
Run of 2026-12-22 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Camoufox | 80.0% (120/150) | 15.7 | 1,561 |
| 2 | Invisible Playwright | 79.3% (119/150) | 16.1 | 1,040 |
| 3 | Clearcote | 76.7% (115/150) | 16.0 | 849 |
| 4 | ShardBrowser | 74.0% (111/150) | 13.3 | 1,272 |
| 5 | Patchright | 72.7% (109/150) | 13.6 | 718 |
| 6 | Zendriver | 72.0% (108/150) | 12.5 | 577 |
| 7 | Crawl4AI | 71.3% (107/150) | 14.7 | 792 |
| 8 | Scrapling | 70.7% (106/150) | 18.2 | 1,029 |
| 9 | SeleniumBase (CDP Mode) | 69.3% (104/150) | 13.0 | 582 |
| 10 | CloakBrowser (0.6.5) | 68.0% (102/150) | 14.8 | 748 |
| 11 | Botasaurus | 66.0% (99/150) | 16.6 | 763 |
| 12 | Chrome (control) | 65.3% (98/150) | 11.7 | 581 |
| 13 | Crawlee | 61.3% (92/150) | 12.2 | 1,561 |
| 14 | Playwright | 60.0% (90/150) | 12.8 | 612 |
| 15 | Lightpanda | 58.0% (87/150) | 9.1 | 182 |
| 16 | wreq | 56.0% (84/150) | 1.6 | 27 |
| 17 | curl_cffi | 54.0% (81/150) | 1.8 | 71 |
| 18 | Obscura | 51.3% (77/150) | 12.3 | 248 |
| 19 | Firecrawl (Self-Hosted) | 46.0% (69/150) | 9.2 | 1,939 |
| 20 | Scrapy | 36.7% (55/150) | 2.1 | 168 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-22)](./benchmarks/open-scraping/results/daily/2026-12-22.json)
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
