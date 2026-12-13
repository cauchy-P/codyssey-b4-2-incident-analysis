# [Bug] CPU 급상승과 임계 위반 후 SIGTERM

## 현상과 조치 비교

동일 VM에서 메모리 한도 512MB, 스레드 비활성화 조건으로 CPU 한도를 10%와 100%로 바꾸었다. 10% 실행은 85초 동안 종료되지 않아 관측기가 종료했고, 100% 실행은 약 24초 후 앱의 `CPU Threshold Violated` 메시지와 종료 상태 143을 기록했다.

## 증거

2026-12-12 같은 실행의 로그 발췌다. CPU 표본 시각은 실행 시작 시각에 경과 시간을 더해 계산했다.

| 시각 (한국 시간) | 로그 발췌 |
|---|---|
| 19:39:46.576 | `Current Load: 54.08%` [앱 로그](../evidence/cpu-proc100-d/app.log#L40) |
| 약 19:39:46.645 | 경과 30.241초, 작업 PID `1401`, OS CPU `58.26%` [커널 표본](../evidence/cpu-proc100-d/proc-cpu.csv#L292) |
| 19:39:46.681 | `CPU Threshold Violated! (54.08%).` [앱 로그](../evidence/cpu-proc100-d/app.log#L41) |
| 19:39:46.749 | `app exited`, `exit status: -15` (SIGTERM) [종료 시각](../evidence/cpu-proc100-d/end.txt), [종료 기록](../evidence/cpu-proc100-d/termination.txt) |

- [10% 실행](../evidence/cpu10/): 설정, 앱 로그, 프로세스 관측, 종료 사유.
- [100% 실행](../evidence/cpu100/): 앱은 52.62% 임계 위반을 기록했으나 관측된 `ps` 값에서는 그에 상응하는 OS CPU 급상승을 확인하지 못했다. `ps %CPU`는 누적 평균이라는 한계도 있다.
- [100% 재실행과 top 연속 표본](../evidence/cpu100-top/): 앱이 52.70% 임계 위반을 기록하고 스스로 종료했을 때 작업 PID 5525의 `top` 표본 75개 중 최대 CPU는 18.8%였다. 이 표본 간의 짧은 급상승은 놓쳤을 수 있다.
- [커널 CPU 시간 반복 A](../evidence/cpu-proc100-a/), [B](../evidence/cpu-proc100-b/), [C](../evidence/cpu-proc100-c/): 독립 스크립트가 직접 자식 PID의 `/proc` CPU 시간을 약 0.2초 간격으로 차분했다. 앱의 임계 위반 수치는 각각 54.06%, 54.02%, 52.27%였고, 관측된 해당 프로세스 최대치는 각각 24.86%, 24.71%, 24.29%였다. B 실행 도중 별도 측정기 자체검증을 수행했으며 A와 C에는 해당 부하가 없었다. 각 실행의 설정·PID·시각·종료 결과는 해당 폴더에 있다.
- [측정기 자체검증](../evidence/cpu-probe-selftest.log): 별도의 의도적 CPU 부하 프로세스에서 같은 시간 차분 계산으로 최대 104.45%를 측정했다. 이 수치는 제공 앱의 CPU 사용률이 아니다.
- [0.1초 간격 재실행](../evidence/cpu-proc100-d/): 실제 작업 PID 1401의 CPU 시간 차분 표본은 19:39:46.645 무렵 58.26%였다. 같은 실행의 앱은 19:39:46.576에 부하 54.08%, 19:39:46.681에 임계 위반을 기록했고 앱 프로세스는 SIGTERM으로 종료됐다. `python3 tests/check_cpu_probe.py`는 이 동일 실행의 시각·측정값·종료 상태를 확인한다. 10% 설정의 앞선 실행은 85초 생존 후 관측기가 종료했다.

## 원인과 판정

0.1초 표본에서 실제 CPU 급상승, 앱 임계 위반과 SIGTERM이 같은 시점에 관측됐다. 이전 0.2초 표본에서 더 낮게 나타난 것은 짧은 급상승이 더 긴 구간에 평균화된 영향과 일치한다. 다만 0.1초 표본에도 커널 클록 해상도와 시점 오차가 있고 앱 내부 수치의 계산법은 확인하지 못했다. 별도 신호 추적 실행에서 앱이 스스로 종료하는 보호 경로를 확인했다. 같은 CPU·메모리 설정으로 앱을 `strace -f -tt -e trace=kill,tkill,tgkill -e signal=SIGTERM` 아래에서 실행했다. 이 실행은 위의 0.1초 관제 실행과 별개다.

| 시각 (한국 시간) | 로그 발췌 |
|---|---|
| 17:01:59.951 | `CPU Threshold Violated!` (내부 부하 약 56.45%) [앱 로그](../evidence/cpu-signal-trace/app.log#L46) |
| 17:01:59.953 | PID `29880`이 `kill(29880, SIGTERM) = 0` 호출 [신호 추적](../evidence/cpu-signal-trace/signal.log#L1) |
| 17:01:59.953 | PID `29880`이 받은 SIGTERM의 발신 PID도 `29880` [신호 추적](../evidence/cpu-signal-trace/signal.log#L2) |

이후 상위 프로세스도 자신에게 SIGTERM을 보냈고 전체 실행의 [종료 상태](../evidence/cpu-signal-trace/termination.txt)는 143이었다. 이 추적은 임계 위반 직후의 앱 내부 보호 종료를 보여 준다. 바이너리가 Watchdog이라는 이름을 출력하지 않아 내부 구성 요소의 이름은 확인할 수 없다.
