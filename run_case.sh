#!/usr/bin/env bash
set -euo pipefail
case_name=${1:?case name required}
memory_limit=${2:?memory limit required}
cpu_limit=${3:?CPU limit required}
multithread=${4:?multithread setting required}
root_dir="$HOME/b42-$case_name"
mkdir -p "$root_dir"/{upload_files,api_keys,logs}
printf '%s\n' agent_api_key_test > "$root_dir/api_keys/secret.key"
export AGENT_HOME="$root_dir" AGENT_PORT=15034
export AGENT_UPLOAD_DIR="$root_dir/upload_files" AGENT_KEY_PATH="$root_dir/api_keys"
export AGENT_LOG_DIR="$root_dir/logs" MEMORY_LIMIT="$memory_limit"
export CPU_MAX_OCCUPY="$cpu_limit" MULTI_THREAD_ENABLE="$multithread"
exec /tmp/agent-leak-app-arm64
