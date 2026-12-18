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
Run of 2026-12-17 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 84.7% (127/150) | 16.8 | 1,016 |
| 2 | Camoufox | 78.7% (118/150) | 16.0 | 1,206 |
| 3 | Clearcote | 74.7% (112/150) | 16.9 | 862 |
| 4 | ShardBrowser | 74.0% (111/150) | 13.5 | 1,277 |
| 5 | SeleniumBase (UC Mode) | 73.3% (110/150) | 16.2 | 662 |
| 6 | Zendriver | 72.7% (109/150) | 13.0 | 541 |
| 7 | Crawl4AI | 72.7% (109/150) | 14.7 | 798 |
| 8 | Chrome (control) | 71.3% (107/150) | 13.6 | 757 |
| 9 | Scrapling | 71.3% (107/150) | 23.1 | 979 |
| 10 | Patchright | 70.7% (106/150) | 13.7 | 707 |
| 11 | CloakBrowser (0.6.5) | 69.3% (104/150) | 14.9 | 689 |
| 12 | Botasaurus | 64.7% (97/150) | 19.5 | 784 |
| 13 | Crawlee | 62.7% (94/150) | 13.0 | 799 |
| 14 | Playwright | 61.3% (92/150) | 13.7 | 662 |
| 15 | Lightpanda | 60.0% (90/150) | 9.0 | 210 |
| 16 | curl_cffi | 58.7% (88/150) | 1.8 | 65 |
| 17 | wreq | 56.0% (84/150) | 1.9 | 25 |
| 18 | Obscura | 46.0% (69/150) | 12.6 | 239 |
| 19 | Firecrawl (Self-Hosted) | 44.0% (66/150) | 9.9 | 2,097 |
| 20 | Scrapy | 38.7% (58/150) | 2.3 | 153 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-17)](./benchmarks/open-scraping/results/daily/2026-12-17.json)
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
