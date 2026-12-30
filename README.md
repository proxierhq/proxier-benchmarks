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
Run of 2026-12-30 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 81.3% (122/150) | 17.1 | 1,009 |
| 2 | ShardBrowser | 77.3% (116/150) | 14.2 | 1,283 |
| 3 | Clearcote | 76.7% (115/150) | 15.5 | 981 |
| 4 | Patchright | 72.0% (108/150) | 13.3 | 715 |
| 5 | Camoufox | 71.3% (107/150) | 16.0 | 1,578 |
| 6 | Crawl4AI | 70.7% (106/150) | 14.8 | 805 |
| 7 | CloakBrowser (0.6.5) | 70.0% (105/150) | 15.1 | 823 |
| 8 | Scrapling | 70.0% (105/150) | 17.9 | 1,107 |
| 9 | Zendriver | 69.3% (104/150) | 11.5 | 614 |
| 10 | SeleniumBase (CDP Mode) | 69.3% (104/150) | 14.6 | 604 |
| 11 | Botasaurus | 68.0% (102/150) | 18.0 | 780 |
| 12 | Chrome (control) | 67.3% (101/150) | 13.0 | 744 |
| 13 | Playwright | 62.7% (94/150) | 13.3 | 693 |
| 14 | Lightpanda | 56.7% (85/150) | 8.1 | 191 |
| 15 | Crawlee | 56.7% (85/150) | 12.9 | 1,411 |
| 16 | curl_cffi | 56.0% (84/150) | 1.6 | 71 |
| 17 | wreq | 54.7% (82/150) | 1.7 | 28 |
| 18 | Obscura | 49.3% (74/150) | 11.2 | 266 |
| 19 | Firecrawl (Self-Hosted) | 47.3% (71/150) | 8.9 | 2,336 |
| 20 | Scrapy | 38.0% (57/150) | 2.3 | 184 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-30)](./benchmarks/open-scraping/results/daily/2026-12-30.json)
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
