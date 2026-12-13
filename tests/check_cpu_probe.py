#!/usr/bin/env python3
"""Verify CPU spike, timing, guard message and exit in the same real run."""
import csv
import datetime
from pathlib import Path
import re
import sys

directory = Path(__file__).resolve().parents[1] / "evidence" / "cpu-proc100-d"
log = (directory / "app.log").read_text()
termination = (directory / "termination.txt").read_text()
start = datetime.datetime.fromisoformat((directory / "start.txt").read_text().strip())
match = re.search(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d+) .*CPU Threshold Violated! \(([0-9.]+)%\)", log, re.MULTILINE)
with (directory / "proc-cpu.csv").open(newline="") as stream:
    samples = list(csv.DictReader(stream))
if match:
    guard_time = datetime.datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S,%f").replace(tzinfo=start.tzinfo)
    guard_value = float(match.group(2))
    nearby = [float(row["cpu_percent"]) for row in samples if abs((start + datetime.timedelta(seconds=float(row["elapsed_seconds"])) - guard_time).total_seconds()) <= 0.5]
else:
    guard_value = float("inf")
    nearby = []
peak = max(nearby, default=0.0)
passed = bool(match and nearby and peak >= guard_value and "app exited" in termination and "exit status: -15" in termination)
print(f"{'PASS' if passed else 'FAIL'}: same-run guard={guard_value:.2f}% nearby worker CPU peak={peak:.2f}% app SIGTERM={'exit status: -15' in termination}")
sys.exit(0 if passed else 1)
