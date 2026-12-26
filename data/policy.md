# Harbor release and test policy (made up for this example)

Harbor ships a new version every second Tuesday. Code freeze is at 5 pm on the Thursday before a release. After the freeze only fixes for critical and high defects may be merged, and each one needs approval from the release manager and one tester.

Defects have four levels. A critical defect blocks all users or loses data and must be fixed before release. A high defect breaks a main feature with no workaround and must be fixed before release unless the product owner signs a waiver. A medium defect has a workaround and must be fixed within 30 days. A low defect is cosmetic and has no deadline. A waiver lasts for one release only.

Critical defects get a first response within 1 hour, at any time of day. High defects get a first response within 4 working hours. Medium and low defects get a first response within 2 working days.

The regression suite has 420 automated tests and runs every night at 2 am. A release needs a pass rate of 98 percent or more, and every failed test needs a linked defect. Tests that fail and then pass on a rerun are marked flaky. A flaky test moves to quarantine after 3 flaky results in 7 days. A quarantined test does not count toward the pass rate, and its owner has 10 working days to fix or delete it.

Performance tests run every Friday on the staging environment. The checkout page must load in under 2 seconds for 95 percent of requests with 500 users at once. A slowdown of more than 10 percent from the last release blocks the release.

Accessibility checks follow WCAG 2.2 level AA. Automated checks run on every pull request. A manual check with a screen reader is done once per quarter by the design team, not by the test team.

Staging is refreshed from production every Sunday, with customer names and emails masked. Testers may not copy production data to their own computers. Access to staging needs a VPN and expires after 90 days without use.

A rollback is started when the error rate stays above 2 percent for 10 minutes after a release. The on-call engineer may start a rollback without approval. A rollback must finish within 15 minutes. A review is held within 5 working days of any rollback, and it does not name individuals.

Test evidence is kept for 18 months. Screenshots are required for failed manual tests only. Exploratory testing sessions last 90 minutes and need a written goal, but not a script.
