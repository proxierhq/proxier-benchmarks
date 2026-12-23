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
Run of 2026-12-23 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Camoufox | 80.7% (121/150) | 15.4 | 1,595 |
| 2 | Invisible Playwright | 80.0% (120/150) | 17.0 | 1,038 |
| 3 | ShardBrowser | 76.0% (114/150) | 12.8 | 1,276 |
| 4 | Clearcote | 75.3% (113/150) | 15.6 | 874 |
| 5 | Crawl4AI | 71.3% (107/150) | 14.3 | 810 |
| 6 | CloakBrowser (0.6.5) | 71.3% (107/150) | 14.8 | 760 |
| 7 | Patchright | 70.7% (106/150) | 13.1 | 736 |
| 8 | Scrapling | 70.7% (106/150) | 18.3 | 1,056 |
| 9 | SeleniumBase (CDP Mode) | 68.7% (103/150) | 14.3 | 580 |
| 10 | Botasaurus | 68.7% (103/150) | 16.1 | 757 |
| 11 | Zendriver | 66.0% (99/150) | 12.0 | 564 |
| 12 | Chrome (control) | 64.7% (97/150) | 13.2 | 646 |
| 13 | Crawlee | 61.3% (92/150) | 12.2 | 1,469 |
| 14 | Playwright | 60.0% (90/150) | 13.9 | 658 |
| 15 | Lightpanda | 58.7% (88/150) | 8.3 | 200 |
| 16 | curl_cffi | 55.3% (83/150) | 2.0 | 71 |
| 17 | wreq | 54.0% (81/150) | 1.7 | 28 |
| 18 | Obscura | 46.7% (70/150) | 11.9 | 257 |
| 19 | Firecrawl (Self-Hosted) | 44.0% (66/150) | 10.0 | 2,171 |
| 20 | Scrapy | 36.7% (55/150) | 2.1 | 169 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-23)](./benchmarks/open-scraping/results/daily/2026-12-23.json)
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
