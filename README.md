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
Run of 2027-01-02 · methodology v1.1 · 150 sites

| Rank | Tool | Success | Median time (s) | Median memory (MB) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | ShardBrowser | 76.7% (115/150) | 13.1 | 1,281 |
| 2 | Invisible Playwright | 76.7% (115/150) | 16.9 | 1,008 |
| 3 | Clearcote | 75.3% (113/150) | 16.1 | 1,006 |
| 4 | Patchright | 72.7% (109/150) | 13.2 | 752 |
| 5 | Crawl4AI | 72.0% (108/150) | 13.6 | 831 |
| 6 | Camoufox | 71.3% (107/150) | 16.5 | 1,574 |
| 7 | Chrome (control) | 70.7% (106/150) | 11.7 | 842 |
| 8 | CloakBrowser (0.6.5) | 70.7% (106/150) | 15.2 | 862 |
| 9 | Zendriver | 70.0% (105/150) | 14.4 | 641 |
| 10 | Scrapling | 70.0% (105/150) | 17.8 | 1,169 |
| 11 | SeleniumBase (CDP Mode) | 68.0% (102/150) | 14.4 | 596 |
| 12 | Botasaurus | 64.7% (97/150) | 17.2 | 801 |
| 13 | Playwright | 62.0% (93/150) | 13.3 | 715 |
| 14 | Lightpanda | 56.7% (85/150) | 8.7 | 212 |
| 15 | wreq | 55.3% (83/150) | 1.7 | 28 |
| 16 | Crawlee | 55.3% (83/150) | 12.9 | 1,491 |
| 17 | curl_cffi | 54.7% (82/150) | 1.8 | 71 |
| 18 | Obscura | 48.0% (72/150) | 11.0 | 258 |
| 19 | Firecrawl (Self-Hosted) | 46.0% (69/150) | 10.5 | 2,373 |
| 20 | Scrapy | 40.0% (60/150) | 2.0 | 175 |

[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2027-01-02)](./benchmarks/open-scraping/results/daily/2027-01-02.json)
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
