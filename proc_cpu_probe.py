#!/usr/bin/env python3
"""Measure each direct worker's CPU time over monotonic intervals in the VM."""
import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

case_name = sys.argv[1]
cpu_limit = sys.argv[2]
duration = int(sys.argv[3]) if len(sys.argv) > 3 else 85
interval = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
if interval < 0.1:
    raise SystemExit("interval must be at least 0.1 seconds")
output_dir = Path.home() / "evidence" / case_name
output_dir.mkdir(parents=True, exist_ok=False)
(output_dir / "settings.txt").write_text(f"memory=512 cpu={cpu_limit} multithread=false interval={interval}s\n")
ticks_per_second = os.sysconf("SC_CLK_TCK")
start = time.monotonic()
previous = {}
with (output_dir / "app.log").open("w") as app_log, (output_dir / "proc-cpu.csv").open("w") as samples:
    samples.write("elapsed_seconds,pid,cpu_percent,rss_pages\n")
    process = subprocess.Popen(["/tmp/run_case.sh", case_name, "512", cpu_limit, "false"], stdout=app_log, stderr=subprocess.STDOUT, start_new_session=True)
    (output_dir / "start.txt").write_text(datetime.datetime.now().astimezone().isoformat() + "\n")
    while process.poll() is None and time.monotonic() - start < duration:
        now = time.monotonic()
        children_path = Path(f"/proc/{process.pid}/task/{process.pid}/children")
        try:
            child_pids = children_path.read_text().split()
        except OSError:
            child_pids = []
        for pid in child_pids:
            try:
                rest = Path(f"/proc/{pid}/stat").read_text().rsplit(") ", 1)[1].split()
                ticks = int(rest[11]) + int(rest[12])
                rss_pages = int(rest[21])
            except (OSError, IndexError, ValueError):
                continue
            if pid in previous:
                old_time, old_ticks = previous[pid]
                cpu = 100 * (ticks - old_ticks) / ticks_per_second / (now - old_time)
                samples.write(f"{now-start:.3f},{pid},{cpu:.2f},{rss_pages}\n")
                samples.flush()
            previous[pid] = (now, ticks)
        time.sleep(interval)
    timed_out = process.poll() is None
    if timed_out:
        os.killpg(process.pid, signal.SIGTERM)
    exit_code = process.wait()
    (output_dir / "end.txt").write_text(datetime.datetime.now().astimezone().isoformat() + "\n")
    (output_dir / "termination.txt").write_text(f"{'observer timeout' if timed_out else 'app exited'}\nexit status: {exit_code}\n")
