"""Write questions.jsonl (for trying prompts) and heldback.jsonl: 50 questions each about policy.md,
with the right answer and the fact check. Every right answer must pass its own check."""
import json, pathlib
from facts import fact_check, parse
Q = """How often does Harbor ship a new version?|Every second Tuesday.
When is the code freeze?|At 5 pm on the Thursday before a release.
Which defects may still be fixed after the code freeze?|Only critical and high defects.
Who must approve a fix that is merged after the freeze?|The release manager and one tester.
How many defect levels are there?|Four.
What makes a defect critical?|It blocks all users or loses data.
What makes a defect high?|It breaks a main feature and has no workaround.
Who can sign a waiver for a high defect?|The product owner.
Can a critical defect be waived?|No. It must be fixed before release.
How long does a waiver last?|One release only.
When must a medium defect be fixed?|Within 30 days.
What is the deadline for fixing a low defect?|There is no deadline.
What is the first response time for a critical defect?|Within 1 hour, at any time of day.
What is the first response time for a high defect?|Within 4 working hours.
What is the first response time for a medium defect?|Within 2 working days.
A critical defect is reported at 3 am on a Sunday. When is the first response due?|By 4 am on that Sunday, because the 1 hour limit applies at any time of day.
How many automated tests are in the regression suite?|420.
When does the regression suite run?|Every night at 2 am.
What pass rate does a release need?|98 percent or more.
A nightly run passes 97 percent. Can Harbor release?|No. A release needs 98 percent or more.
What must every failed test have before a release?|A linked defect.
What is a flaky test?|A test that fails and then passes on a rerun.
When does a flaky test move to quarantine?|After 3 flaky results in 7 days.
Does a quarantined test count toward the pass rate?|No.
How long does the owner have to deal with a quarantined test?|10 working days to fix or delete it.
When do performance tests run?|Every Friday.
Where do performance tests run?|On the staging environment.
How fast must the checkout page load?|In under 2 seconds for 95 percent of requests with 500 users at once.
How many users at once are simulated in the checkout page target?|500.
Performance is 12 percent slower than the last release. What happens?|The release is blocked, because the slowdown is more than 10 percent.
Performance is 8 percent slower than the last release. Does that block the release?|No. Only a slowdown of more than 10 percent blocks it.
Which accessibility standard does Harbor follow?|WCAG 2.2 level AA.
When do automated accessibility checks run?|On every pull request.
How often is the manual screen reader check done?|Once per quarter.
Which team does the manual screen reader check?|The design team.
How often is staging refreshed from production?|Every Sunday.
What is masked when staging is refreshed?|Customer names and emails.
May testers copy production data to their own computers?|No.
What do you need to reach staging?|A VPN.
When does staging access expire?|After 90 days without use.
When is a rollback started?|When the error rate stays above 2 percent for 10 minutes after a release.
The error rate is 3 percent for 5 minutes after a release. Is a rollback started?|No. It must stay above 2 percent for 10 minutes.
Does the on-call engineer need approval to start a rollback?|No.
How quickly must a rollback finish?|Within 15 minutes.
When is the review after a rollback held?|Within 5 working days.
Does the rollback review name individuals?|No.
How long is test evidence kept?|18 months.
When are screenshots required?|For failed manual tests only.
How long is an exploratory testing session?|90 minutes.
Does an exploratory testing session need a script?|No. It needs a written goal, but not a script."""
HERE = pathlib.Path(__file__).parent
rows = [dict(zip(("question", "expected"), l.split("|"))) for l in Q.splitlines()]
checks = [[c.strip() for c in l.split("::")] for l in (HERE / "checks_dev.txt").read_text().splitlines()]
for i, (r, (key, must, must_not)) in enumerate(zip(rows, checks, strict=True), 1):
    assert key == f"q{i:02d}"
    r.update(must=parse(must), must_not=parse(must_not))
held = []
for l in (HERE / "heldback.txt").read_text().splitlines():
    question, expected, must, must_not = [c.strip() for c in l.split("::")]
    held.append({"question": question, "expected": expected, "must": parse(must), "must_not": parse(must_not)})
assert len(rows) == len(held) == 50 and len({r["question"] for r in rows + held}) == 100
for name, part, letter in (("questions.jsonl", rows, "q"), ("heldback.jsonl", held, "h")):
    with open(HERE / name, "w") as f:
        for i, r in enumerate(part, 1):
            assert fact_check(r["expected"], r["must"], r["must_not"]), r
            f.write(json.dumps({"id": f"{letter}{i:02d}", **r}) + "\n")
