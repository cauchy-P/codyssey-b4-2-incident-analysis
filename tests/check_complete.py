#!/usr/bin/env python3
"""Verify the automatically checkable evidence in the reports."""
from datetime import time
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
evidence = root / "evidence"
checks = []

def check(label: str, condition: bool) -> None:
    checks.append(condition)
    print(f"{'PASS' if condition else 'FAIL'}: {label}")

def content(path: Path) -> str:
    return path.read_text(errors="replace") if path.exists() else ""

for case in ("oom-monitor-50", "oom-monitor-150"):
    case_dir = evidence / case
    check(f"{case} MemoryGuard and monitor", "Memory limit exceeded" in content(case_dir / "app.log") and bool(content(case_dir / "monitor.log")))
on_log = content(evidence / "deadlock-on" / "app.log")
off_log = content(evidence / "cpu10" / "app.log")
check("deadlock on/off logs", on_log.count("WAITING for") >= 2 and "CpuWorker" in off_log)
check("three reports", all((root / "reports" / f"{name}.md").exists() for name in ("oom", "cpu", "deadlock")))
probe_check = subprocess.run([sys.executable, str(root / "tests" / "check_cpu_probe.py")], check=False)
check("same-run CPU log evidence: spike, guard log and SIGTERM", probe_check.returncode == 0)
signal_case = evidence / "cpu-signal-trace"
trace = content(signal_case / "signal.log")
signal_attempt = re.search(r"(?m)^(\d+) (\S+) kill\(\1, SIGTERM\) = 0$", trace)
guard_event = re.search(
    r"(?m)^\d{4}-\d\d-\d\d (\S+) \[CRITICAL\] \[CpuWorker\] CPU Threshold Violated",
    content(signal_case / "app.log"),
)
check(
    "CPU guard violation followed by SIGTERM from the same process",
    bool(signal_attempt and guard_event)
    and time.fromisoformat(guard_event.group(1).replace(",", ".")) <= time.fromisoformat(signal_attempt.group(2))
    and f"si_pid={signal_attempt.group(1)}," in trace
    and "exit status: 143" in content(signal_case / "termination.txt"),
)
sys.exit(0 if all(checks) else 1)
