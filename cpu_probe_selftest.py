#!/usr/bin/env python3
"""Check the proc tick calculation with an intentionally busy test process."""
from pathlib import Path
import os
import subprocess
import sys
import time

process = subprocess.Popen([sys.executable, "-c", "import time\nend=time.monotonic()+3\nwhile time.monotonic()<end: pass"])
ticks_per_second = os.sysconf("SC_CLK_TCK")
samples = []
last_ticks = None
last_time = None
while process.poll() is None:
    now = time.monotonic()
    try:
        rest = Path(f"/proc/{process.pid}/stat").read_text().rsplit(") ", 1)[1].split()
        ticks = int(rest[11]) + int(rest[12])
    except (OSError, IndexError):
        break
    if last_ticks is not None:
        samples.append(100 * (ticks - last_ticks) / ticks_per_second / (now - last_time))
    last_ticks, last_time = ticks, now
    time.sleep(0.2)
peak = max(samples, default=0)
print(f"deliberately busy CPU test: {len(samples)} samples; peak={peak:.2f}%")
sys.exit(0 if len(samples) >= 3 and peak >= 50 else 1)
