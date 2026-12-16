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
Run of 2026-12-16 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 83.3% (125/150) | 16.2 | 1,022 |
| 2 | Clearcote | 80.0% (120/150) | 16.7 | 872 |
| 3 | Camoufox | 78.0% (117/150) | 15.4 | 1,173 |
| 4 | ShardBrowser | 76.7% (115/150) | 13.4 | 1,286 |
| 5 | SeleniumBase (UC Mode) | 73.3% (110/150) | 17.2 | 627 |
| 6 | Zendriver | 72.7% (109/150) | 13.1 | 513 |
| 7 | CloakBrowser (0.6.5) | 72.7% (109/150) | 14.5 | 658 |
| 8 | Crawl4AI | 72.0% (108/150) | 14.8 | 789 |
| 9 | Patchright | 70.0% (105/150) | 13.0 | 709 |
| 10 | Scrapling | 70.0% (105/150) | 22.8 | 962 |
| 11 | Chrome (control) | 69.3% (104/150) | 12.8 | 705 |
| 12 | Botasaurus | 69.3% (104/150) | 18.1 | 756 |
| 13 | Crawlee | 62.7% (94/150) | 13.4 | 739 |
| 14 | Playwright | 62.7% (94/150) | 13.4 | 668 |
| 15 | curl_cffi | 61.3% (92/150) | 1.8 | 65 |
| 16 | Lightpanda | 60.0% (90/150) | 9.1 | 207 |
| 17 | wreq | 56.7% (85/150) | 1.9 | 24 |
| 18 | Obscura | 50.0% (75/150) | 11.6 | 246 |
| 19 | Firecrawl (Self-Hosted) | 43.3% (65/150) | 9.6 | 1,876 |
| 20 | Scrapy | 36.7% (55/150) | 2.3 | 152 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-16)](./benchmarks/open-scraping/results/daily/2026-12-16.json)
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
