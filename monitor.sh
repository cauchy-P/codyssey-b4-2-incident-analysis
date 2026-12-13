#!/usr/bin/env bash
set -u
launcher=${1:?launcher PID required}
out_dir=${2:?output directory required}
duration=${3:?duration in seconds required}
start=$SECONDS
while kill -0 "$launcher" 2>/dev/null && (( SECONDS - start < duration )); do
  printf '\n[%s]\n' "$(date --iso-8601=seconds)" >> "$out_dir/monitor.log"
  ps -p "$launcher" -o pid=,ppid=,%cpu=,%mem=,rss=,stat=,args= >> "$out_dir/monitor.log" || true
  for child in $(pgrep -P "$launcher" || true); do
    ps -p "$child" -o pid=,ppid=,%cpu=,%mem=,rss=,stat=,args= >> "$out_dir/monitor.log" || true
    printf '\n[%s]\n' "$(date --iso-8601=seconds)" >> "$out_dir/threads.log"
    ps -L -p "$child" -o pid=,tid=,%cpu=,%mem=,stat=,wchan:24= >> "$out_dir/threads.log" || true
    printf '\n[%s]\n' "$(date --iso-8601=seconds)" >> "$out_dir/top.log"
    top -b -n 2 -d 0.2 -p "$child" >> "$out_dir/top.log" 2>&1 || true
  done
  sleep 0.5
done
