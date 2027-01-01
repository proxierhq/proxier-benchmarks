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
Run of 2027-01-01 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 83.3% (125/150) | 16.8 | 1,013 |
| 2 | ShardBrowser | 77.3% (116/150) | 14.4 | 1,270 |
| 3 | Clearcote | 76.7% (115/150) | 15.9 | 987 |
| 4 | Patchright | 72.7% (109/150) | 13.8 | 735 |
| 5 | Camoufox | 72.0% (108/150) | 15.8 | 1,570 |
| 6 | Scrapling | 70.0% (105/150) | 18.3 | 1,152 |
| 7 | Crawl4AI | 68.7% (103/150) | 14.3 | 811 |
| 8 | Zendriver | 68.0% (102/150) | 11.8 | 635 |
| 9 | CloakBrowser (0.6.5) | 68.0% (102/150) | 13.8 | 843 |
| 10 | Botasaurus | 68.0% (102/150) | 16.2 | 808 |
| 11 | Chrome (control) | 67.3% (101/150) | 11.8 | 813 |
| 12 | SeleniumBase (CDP Mode) | 67.3% (101/150) | 13.7 | 596 |
| 13 | Crawlee | 64.7% (97/150) | 12.4 | 1,760 |
| 14 | Playwright | 62.7% (94/150) | 13.6 | 700 |
| 15 | curl_cffi | 56.7% (85/150) | 1.7 | 71 |
| 16 | Lightpanda | 56.7% (85/150) | 8.7 | 196 |
| 17 | wreq | 54.0% (81/150) | 1.8 | 28 |
| 18 | Obscura | 47.3% (71/150) | 11.7 | 262 |
| 19 | Firecrawl (Self-Hosted) | 45.3% (68/150) | 9.0 | 2,356 |
| 20 | Scrapy | 39.3% (59/150) | 2.1 | 174 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2027-01-01)](./benchmarks/open-scraping/results/daily/2027-01-01.json)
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
