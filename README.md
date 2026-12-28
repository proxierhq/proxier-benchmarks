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
Run of 2026-12-28 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Camoufox | 84.7% (127/150) | 16.6 | 1,584 |
| 2 | Invisible Playwright | 82.0% (123/150) | 16.1 | 1,001 |
| 3 | Clearcote | 74.7% (112/150) | 15.9 | 945 |
| 4 | Patchright | 72.7% (109/150) | 13.2 | 723 |
| 5 | ShardBrowser | 72.7% (109/150) | 14.3 | 1,292 |
| 6 | Crawl4AI | 71.3% (107/150) | 14.5 | 826 |
| 7 | SeleniumBase (CDP Mode) | 70.0% (105/150) | 13.8 | 610 |
| 8 | CloakBrowser (0.6.5) | 70.0% (105/150) | 14.7 | 796 |
| 9 | Scrapling | 69.3% (104/150) | 17.2 | 1,050 |
| 10 | Zendriver | 68.0% (102/150) | 12.8 | 615 |
| 11 | Botasaurus | 65.3% (98/150) | 16.5 | 782 |
| 12 | Chrome (control) | 64.7% (97/150) | 11.9 | 709 |
| 13 | Playwright | 61.3% (92/150) | 14.3 | 689 |
| 14 | Crawlee | 60.7% (91/150) | 13.2 | 2,107 |
| 15 | Lightpanda | 58.0% (87/150) | 8.4 | 197 |
| 16 | curl_cffi | 55.3% (83/150) | 1.7 | 71 |
| 17 | wreq | 54.7% (82/150) | 1.9 | 28 |
| 18 | Obscura | 50.7% (76/150) | 12.8 | 264 |
| 19 | Firecrawl (Self-Hosted) | 48.7% (73/150) | 10.5 | 1,951 |
| 20 | Scrapy | 37.3% (56/150) | 2.2 | 184 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-28)](./benchmarks/open-scraping/results/daily/2026-12-28.json)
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
