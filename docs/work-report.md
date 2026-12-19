# B4-2 작업 보고서 · 실험 설계와 재현 절차

실험마다 앱 설정 하나만 바꾸고 나머지 두 값은 고정했다. 메모리와 CPU 실험에서는 생존 시간과 종료 주체를, 교착 실험에서는 프로세스가 살아 있는 동안 작업이 계속됐는지를 비교했다.

## 1. 비교할 두 실행 고르기

| 확인하려는 내용 | 그대로 둔 설정 | 비교한 기록 | 결과를 판단한 기준 |
|---|---|---|---|
| 메모리 한도를 높이면 더 오래 실행되는가? | CPU 100%, 멀티스레드 비활성 | [50MB](../logs/oom-monitor-50/)와 [150MB](../logs/oom-monitor-150/) | 시작부터 종료까지 약 6초와 17초 |
| CPU 설정에 따라 종료 여부가 달라지는가? | 메모리 512MB, 멀티스레드 비활성 | [10%](../logs/cpu10/)와 [100%](../logs/cpu100/) | 85초 후 관측 도구가 중지한 경우와 약 24초에 먼저 끝난 경우 |
| 두 작업을 함께 실행하면 멈추는가? | 메모리 512MB, CPU 10% | [켬](../logs/deadlock-on/)과 [끔](../logs/cpu10/) | 두 실행이 모두 관찰된 첫 85초 안에 작업 기록이 계속 늘었는가? |

`cpu10`은 두 가지 비교에 쓴 하나의 실행이다. 교착이 발생한 실행은 95초까지 관찰했지만 시작 약 10초 뒤부터 작업 기록이 끊겼다. 프로그램이 남아 있던 시간과 일을 진행한 시간은 다르다.

## 2. 스크립트별 역할과 출력 파일

| 파일 | 역할 | 확인할 결과 |
|---|---|---|
| [run_case.sh](../run_case.sh) | 실행별 폴더를 만들고 한도와 멀티스레드 여부를 앱에 전달한다. | [앱이 읽은 설정](../logs/oom50/app.log#L13) |
| [observe_case.sh](../observe_case.sh) | 앱을 시작하고 정해진 시간까지 관찰한다. 아직 살아 있으면 중지한다. | 설정, 시작·종료 시각, 종료 사유 |
| [monitor.sh](../monitor.sh) | 부모와 자식의 자원 사용량, 스레드 대기 상태를 반복해서 기록한다. | `monitor.log`, `threads.log`, `top.log` |
| [proc_cpu_probe.py](../proc_cpu_probe.py) | CPU를 짧게 사용한 순간을 찾기 위해 별도 실행에서 작업별 누적 CPU 시간의 차이를 구한다. | [시간별 CPU 표본](../logs/cpu-proc100-d/proc-cpu.csv) |

기본 관제는 한 차례 수집을 마친 뒤 0.5초 동안 쉰다. 명령 실행에도 시간이 들기 때문에 표본 수에 0.5를 곱해 경과 시간을 구하면 오차가 생긴다. 생존 시간은 시작과 종료 파일로 계산했다.

## 3. 저장된 기록으로 한 사례 따라가기

독립작업 폴더에서 다음 명령을 실행한다. 설정과 종료 사유가 같은 실행에 속하도록 경로를 하나로 고정했다.

```bash
d=logs/oom-monitor-150
cat "$d/settings.txt" "$d/start.txt" "$d/end.txt"
tail -n 3 "$d/monitor.log"
tail -n 3 "$d/app.log"
cat "$d/termination.txt"
```

1. **조건** · 메모리 150MB, CPU 100%, 멀티스레드 비활성을 확인한다.
2. **시간** · 17:02:49부터 17:03:06까지 약 17초다. 첫 힙 표본부터 계산하면 부팅 시간이 빠진다.
3. **대상** · 관제 마지막 행의 PID 29984와 앱이 종료 대상으로 적은 29984가 일치한다.
4. **이유** · 앱은 힙이 한도에 도달했다고 기록했다. 관측 도구는 기한 전에 실행이 끝났다고 기록했다.

같은 명령에서 경로를 `logs/oom-monitor-50`으로 바꿔 실행한다. [가이드 2-1~2-3](peer-review-study-guide.md)을 참고해 두 실행의 생존 시간과 종료 대상 PID를 직접 비교한다.

### 관측기 종료와 앱 종료 구분

[observe_case.sh](../observe_case.sh)는 실행 직후 런처 PID를 저장하고 [monitor.sh](../monitor.sh)가 반환되면 `kill -0`으로 런처가 남아 있는지 확인한다. 남아 있으면 `observation timeout`을 기록하고 자식과 런처에 종료 신호를 보낸다. 이 경우 기록된 생존 시간은 관측한 하한이다.

기한 전에 끝난 실행도 `termination.txt`만으로는 원인을 확정할 수 없다. 마지막 앱 메시지와 같은 시각의 프로세스 기록을 대조한다. [CPU 실험](reports/cpu.md)에서는 신호 발신자가 쟁점이어서 별도 실행에서 `strace -f -tt -e trace=kill,tkill,tgkill -e signal=SIGTERM`으로 자식의 신호 호출과 수신 시각까지 기록했다.

## 4. 기존 가상 머신에서 다시 실행하기

아래는 기존 Lima 가상 머신 `b42`를 쓰는 경우다. 저장소에는 가상 머신과 제공 앱이 없다. VM 안의 `/tmp/agent-leak-app-arm64`에 실행 가능한 제공 파일을 준비한다. 앱이 포트 15034를 사용하므로 앞선 실행이 끝난 다음 하나씩 실행한다.

호스트의 독립작업 폴더에서 시작한다. 이미 VM이 실행 중이면 시작 명령은 생략한다.

```bash
export LIMA_HOME="$PWD/.lima"
limactl start b42
limactl copy run_case.sh observe_case.sh monitor.sh proc_cpu_probe.py b42:/tmp/
limactl shell b42 -- bash -lc 'chmod +x /tmp/run_case.sh && test -x /tmp/agent-leak-app-arm64'
```

일반 관제 명령의 인수는 **실행 이름, 메모리 한도(MB), CPU 설정(%), 멀티스레드 여부, 관찰할 초** 순서다. 아래 예시는 메모리 한도 50MB를 시험한다.

```bash
limactl shell b42 -- bash -lc 'bash /tmp/observe_case.sh review-50 50 100 false 90'
limactl copy -r b42:/home/hyun.guest/logs/review-50 ./logs/
```

짧은 CPU 측정은 **실행 이름, CPU 설정, 관찰할 초, 측정 간격(초)** 순서다. 이 도구는 메모리를 512MB로 두고 동시 작업을 끈다.

```bash
limactl shell b42 -- bash -lc 'python3 /tmp/proc_cpu_probe.py review-short 100 85 0.1'
limactl copy -r b42:/home/hyun.guest/logs/review-short ./logs/
```

실행 이름은 매번 새로 정하고 복사 경로도 같은 이름으로 바꾼다. 일반 관제에서 이름을 재사용하면 새 기록과 이전 기록이 섞일 수 있다. 위 홈 경로는 실험 계정 기준이다. 새 결과는 [검증표](verification-plan.md)에 따라 직접 대조한다.
