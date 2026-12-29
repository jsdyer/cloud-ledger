# Cloud Ledger

[Open Cloud Ledger](https://coolcode.ca/cloud-ledger/)

<!-- coolcode:guide -->
Open the Statistics Canada Azure example. The first filing names Azure and explains its connection to the census. Follow the procurement ID to see two changes that a product search misses. Try Copilot to see which suppliers appear in the paperwork. Compare the filings with four fiscal years of SSC-wide cloud consumption. Expand the chart for exact amounts and separate brokering fees.
<!-- /coolcode:guide -->

## Find a filing

Start with a supplier, product, word or reference. Results update as you type. Enter or **Search** moves to the matching filings. **Filters** reveals the supplier list, wording groups, department, year, quarter, scope, instrument, bid procedure and sort order. **Compare** jumps to the chart. The CSV includes all matches, even when only the first 25 appear. New searches stay on this device. Comparison links and chart bars include the search in the URL.

References can repeat across institutions. Search results identify the institution, the supplier and the signed change or original value. When several institutions share the exact reference, the count appears above the results. Open **Coverage & dates** for the publication window and **Filing details** for the original value, amendment, total at disclosure and bilingual text. An individual reference opens with its details expanded. Each of the four contract stories starts with a short answer and links to the relevant filings in both languages. The original notes, linked procurement histories and charts remain available.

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

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/cloud-ledger/actions) with the [published freshness data](https://coolcode.ca/cloud-ledger/data/status.json).
<!-- /schedule-reliability -->

## Browser download size

Contract fields travel in columns so repeated departments, periods and descriptions can share text. The existing edition download stays available. The complete public JSON keeps its address and is the fallback when streaming decompression or the smaller copy is unavailable. No new service is needed.

Run `python3 scripts/build.py` to regenerate the browser copies. The build compares gzip sizes and warns if an optimized file exceeds 1,200,000 bytes. This is a project performance target. After building, run `node tests/check-downloads.mjs` to compare every decoded field with the original and exercise fallback responses.
