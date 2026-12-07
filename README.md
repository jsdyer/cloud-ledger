# Cloud Ledger

[Open Cloud Ledger](https://coolcode.ca/cloud-ledger/)

<!-- coolcode:guide -->
Open the Statistics Canada Azure example. The first filing names Azure and explains its connection to the census. Follow the procurement ID to see two changes that a product search misses. Try Copilot to see which suppliers appear in the paperwork. Compare the filings with four fiscal years of SSC-wide cloud consumption. Expand the chart for exact amounts and separate brokering fees.
<!-- /coolcode:guide -->

## What the directory covers

The December 6, 2026 edition checks 1,336,144 federal source rows. From 2017–18 Q1 to 2026–27 Q2, 21,386 filings matched 31 named supplier families. Searching descriptions and comments in both languages found 2,569 wording matches, including 1,535 outside the supplier selection. The combined directory has 22,921 rows across 88 institutions. The two routes can overlap, so each input row enters only once. Spelling variants are reviewed individually. A technology supplier can sell unrelated goods, and an acronym can match unrelated text.

Start with [Statistics Canada and Azure](https://coolcode.ca/cloud-ledger/stories/statcan-azure/), [the CRTC and OpenAI](https://coolcode.ca/cloud-ledger/stories/crtc-openai/), [a music delegation that matches Copilot](https://coolcode.ca/cloud-ledger/stories/copilot-music/) or [Library and Archives Canada and AWS](https://coolcode.ca/cloud-ledger/stories/library-aws/). Each example links to the original federal filings. The chart can rank suppliers or institutions and show years or quarters. Money rankings use absolute size and retain the sign of reductions. Select a bar to inspect records. Free text searches both languages and identifiers locally. A shared comparison or a filtered link includes your terms in its address.

Original totals use contract rows coded C. Amendment totals use signed changes on A rows. Missing amounts contribute to neither sum. Standing offers and other filings stay visible in row counts. Restatements can repeat amounts. A matching procurement ID within one department is a research lead. A department can reuse a number and our selection can omit related rows. Shared histories intentionally clear other filters. Nothing establishes cash paid, ownership or server location. CSV currency fields are integer Canadian cents. Text beginning with a spreadsheet formula character gets a leading apostrophe on export.

[Open Government contracts and dictionary](https://open.canada.ca/data/en/dataset/d8f85d91-7dec-4fd1-8055-483b77225d8b). Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

## Expand or customize

Edit `config.json` to change the first fiscal quarter, supplier aliases or wording groups. Alias matching ignores accents, punctuation and case and requires a complete normalized name. Wording matches whole phrases including punctuation variants in either description and both comment fields in each language. Check examples for ambiguous matches. Edit `scripts/stories.py` for reviewed histories and update `tool.json` and the hub for new routes. Review the supporting figures after source corrections.

Run `python scripts/refresh.py` or pass `--file contracts.csv` with the current download. Both paths check the federal catalogue size and checksum before processing. Commit the gzip files, index and status together. The Tuesday workflow repeats this process weekly. The offline build combines the yearly files into one compressed browser download, plus the public JSON fallback. No API key is needed.

## Development

Run `node --test tests/*.test.mjs`, `python -m unittest discover -s tests` and `python scripts/build.py`. Submit reviewed data and code together. Every Pages deployment runs its desktop and mobile browser checks first.

<!-- schedule-reliability -->
## Schedule reliability

Public GitHub repositories can have scheduled workflows disabled after 60 days of inactivity. A separate weekly [schedule guard](.github/workflows/schedule-guard.yml) calls GitHub's enable-workflow API for an explicit list of refresh workflows and itself. It can restore workflows disabled for inactivity, preserves manually disabled workflows, and runs independently of collection failures.

The separate schedule guard remains a mitigation, not a scheduling guarantee. The independent [CoolCode refresh watchdog](https://github.com/jsdyer/jsdyer.github.io/blob/main/services/refresh-watchdog/README.md) is maintained in GitHub and uses the generated workflow and freshness registry; do not maintain another target list here. Using it requires installation on a Linux server and GitHub credentials with access to this repository. A generated target does not prove that a private server has adopted it; verify the installed service's report. The guard does not collect data, create dummy commits or change source/check timestamps. Successful collection and published data freshness still need monitoring.
<!-- /schedule-reliability -->
