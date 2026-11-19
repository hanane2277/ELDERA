"""Prints the Android unit-test results (per test class) from the Gradle XML reports."""
import xml.etree.ElementTree as ET
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[2] / "android/app/build/test-results/testDebugUnitTest"

total = failed = 0
print(f"{'Test class':<52}{'Tests':>6}{'Failed':>8}")
print("-" * 66)
for f in sorted(REPORTS.glob("TEST-*.xml")):
    suite = ET.parse(f).getroot()
    n, bad = int(suite.get("tests")), int(suite.get("failures")) + int(suite.get("errors"))
    total, failed = total + n, failed + bad
    name = suite.get("name").replace("com.eldera.app.", "")
    print(f"{'PASS' if bad == 0 else 'FAIL'}  {name:<46}{n:>6}{bad:>8}")
print("-" * 66)
print(f"Total: {total} tests, {total - failed} passed, {failed} failed")
