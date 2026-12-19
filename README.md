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
Run of 2026-12-19 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | Invisible Playwright | 86.7% (130/150) | 16.3 | 1,040 |
| 2 | Camoufox | 82.7% (124/150) | 16.0 | 1,197 |
| 3 | Clearcote | 78.7% (118/150) | 15.8 | 846 |
| 4 | ShardBrowser | 78.0% (117/150) | 13.6 | 1,313 |
| 5 | Patchright | 74.7% (112/150) | 12.6 | 703 |
| 6 | Crawl4AI | 73.3% (110/150) | 14.4 | 800 |
| 7 | Scrapling | 72.7% (109/150) | 21.5 | 1,048 |
| 8 | CloakBrowser (0.6.5) | 71.3% (107/150) | 14.2 | 703 |
| 9 | SeleniumBase (CDP Mode) | 70.7% (106/150) | 13.7 | 592 |
| 10 | Chrome (control) | 70.0% (105/150) | 11.8 | 785 |
| 11 | Zendriver | 70.0% (105/150) | 12.7 | 552 |
| 12 | Crawlee | 67.3% (101/150) | 13.2 | 854 |
| 13 | Botasaurus | 67.3% (101/150) | 17.1 | 777 |
| 14 | Lightpanda | 65.3% (98/150) | 8.2 | 198 |
| 15 | Playwright | 61.3% (92/150) | 14.1 | 694 |
| 16 | curl_cffi | 58.7% (88/150) | 1.8 | 65 |
| 17 | wreq | 53.3% (80/150) | 1.8 | 28 |
| 18 | Firecrawl (Self-Hosted) | 41.3% (62/150) | 9.1 | 2,195 |
| 19 | Obscura | 40.0% (60/150) | 11.5 | 235 |
| 20 | Scrapy | 38.0% (57/150) | 2.3 | 165 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-19)](./benchmarks/open-scraping/results/daily/2026-12-19.json)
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
