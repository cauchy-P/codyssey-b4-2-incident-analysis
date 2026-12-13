#!/usr/bin/env bash
set -u
case_name=${1:?case name required}
memory_limit=${2:?memory limit required}
cpu_limit=${3:?CPU limit required}
multithread=${4:?multithread setting required}
duration=${5:-90}
script_dir=$(dirname "$0")
out_dir="$HOME/evidence/$case_name"
mkdir -p "$out_dir"
printf 'memory=%s cpu=%s multithread=%s\n' "$memory_limit" "$cpu_limit" "$multithread" > "$out_dir/settings.txt"
date --iso-8601=seconds > "$out_dir/start.txt"
bash "$script_dir/run_case.sh" "$case_name" "$memory_limit" "$cpu_limit" "$multithread" > "$out_dir/app.log" 2>&1 &
launcher=$!
printf '%s\n' "$launcher" > "$out_dir/launcher.pid"
bash "$script_dir/monitor.sh" "$launcher" "$out_dir" "$duration"
if kill -0 "$launcher" 2>/dev/null; then
  printf 'observation timeout after %s seconds\n' "$duration" > "$out_dir/termination.txt"
  pkill -P "$launcher" 2>/dev/null || true
  kill "$launcher" 2>/dev/null || true
else
  printf 'process exited before timeout\n' > "$out_dir/termination.txt"
fi
wait "$launcher"; status=$?
printf 'exit status: %s\n' "$status" >> "$out_dir/termination.txt"
date --iso-8601=seconds > "$out_dir/end.txt"
