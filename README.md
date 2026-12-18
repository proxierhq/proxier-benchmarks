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
Run of 2026-12-18 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 82.7% (124/150) | 16.3 | 1,038 |
| 2 | Camoufox | 78.0% (117/150) | 16.2 | 1,194 |
| 3 | Clearcote | 76.7% (115/150) | 15.9 | 845 |
| 4 | ShardBrowser | 76.0% (114/150) | 14.1 | 1,307 |
| 5 | Crawl4AI | 72.0% (108/150) | 15.5 | 785 |
| 6 | Patchright | 71.3% (107/150) | 14.7 | 698 |
| 7 | Scrapling | 71.3% (107/150) | 21.6 | 1,015 |
| 8 | Zendriver | 70.7% (106/150) | 12.4 | 544 |
| 9 | CloakBrowser (0.6.5) | 70.0% (105/150) | 14.9 | 691 |
| 10 | Botasaurus | 67.3% (101/150) | 19.1 | 792 |
| 11 | Crawlee | 66.7% (100/150) | 12.7 | 871 |
| 12 | SeleniumBase (CDP Mode) | 66.7% (100/150) | 14.4 | 592 |
| 13 | Chrome (control) | 66.0% (99/150) | 12.5 | 794 |
| 14 | Playwright | 62.7% (94/150) | 12.1 | 685 |
| 15 | Lightpanda | 59.3% (89/150) | 8.3 | 204 |
| 16 | curl_cffi | 56.7% (85/150) | 1.7 | 65 |
| 17 | wreq | 53.3% (80/150) | 1.8 | 27 |
| 18 | Obscura | 46.7% (70/150) | 12.3 | 249 |
| 19 | Firecrawl (Self-Hosted) | 42.7% (64/150) | 9.3 | 2,134 |
| 20 | Scrapy | 36.7% (55/150) | 2.0 | 156 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-18)](./benchmarks/open-scraping/results/daily/2026-12-18.json)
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
