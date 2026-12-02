"""Print a Markdown summary of an Allure report (used as the GitHub Actions job summary)."""
import json
import sys
from pathlib import Path

report = Path(sys.argv[1] if len(sys.argv) > 1 else "allure-report")
summary_file = report / "widgets" / "summary.json"
if not summary_file.exists():
    print("No Allure summary found.")
    sys.exit(0)

stats = json.loads(summary_file.read_text(encoding="utf-8"))["statistic"]
print("## Test results\n")
print("| Total | Passed | Failed | Broken | Skipped |")
print("|---|---|---|---|---|")
print(f"| {stats['total']} | {stats['passed']} | {stats['failed']} | {stats['broken']} | {stats['skipped']} |")
print("\nDownload the full report from the **allure-report** artifact of this run.")
