# B4-2 · 미션 명세와 제출 증거 대조표

`미션 명세.md`의 필수 항목을 기준으로 작성했다. 원문은 로컬 과제 폴더에 있다. 저장소만 보는 경우 아래 표에서 요건과 증거를 함께 확인할 수 있다. [제출 저장소](https://github.com/cauchy-P/codyssey-b4-2-incident-analysis)에는 보고서와 원본 로그가 포함된다.

**확인**은 연결된 실행에서 해당 동작을 관찰했다는 뜻이다. **부분 확인**은 관찰한 범위와 추가 근거가 필요한 부분을 분리해 적었다. 각 항목의 근거를 직접 설명할 수 있는지는 [자가 점검표](verification-plan.md)에서 확인한다.

## §2 · 제출 형식과 분석 범위

| 요건 | 검토 방법 | 상태 |
|---|---|---|
| §2.1 장애별 GitHub Issue 형식 보고서 3건 | [OOM](reports/oom.md), [CPU](reports/cpu.md), [Deadlock](reports/deadlock.md)의 제목과 현상, 재현 조건, 증거, 원인, 조치 전후 결과를 확인한다. | 확인 |
| §2.2 관제 수치와 앱 로그 | [RSS](../logs/oom-monitor-150/monitor.log), [top](../logs/cpu100-top/top.log), [스레드 상태](../logs/deadlock-on/threads.log)를 각 보고서의 발췌와 대조한다. | 확인 |
| §2.1~2.2 기술적 원인과 OS 원리 | [측정값 해석](lesson.md)과 보고서에서 종료·대기 원인을 설명했다. 메모리가 계속 증가하는 코드 경로와 앱 내부 CPU 계산식은 확인되지 않았다. | 부분 확인 |
| §2.2 임시 조치와 결과 | [실험 비교표](work-report.md)에서 변경한 환경변수와 고정한 조건, 결과의 차이를 확인한다. | 확인 |

## §2.3 및 §4.2~4.4 · 장애별 필수 증거

| 요구사항 | 원본에서 대조할 내용 | 상태 |
|---|---|---|
| 메모리 상승 | [PID 29984의 관제 로그](../logs/oom-monitor-150/monitor.log)에서 RSS 16,676 → 144,892 KiB | 확인 |
| 보호 종료 | [한도 도달과 종료 대상](../logs/oom-monitor-150/app.log#L36), [기한 전 종료](../logs/oom-monitor-150/termination.txt) | 확인 |
| MEMORY_LIMIT 비교 | [50MB](../logs/oom-monitor-50/) 약 6초와 [150MB](../logs/oom-monitor-150/) 약 17초. [최초 50MB](../logs/oom50/)와 [150MB](../logs/oom150/)에서도 같은 방향 | 확인 |
| 대상 PID의 CPU 급상승 | [PID 1401의 표본](../logs/cpu-proc100-d/proc-cpu.csv#L291)과 [임계 위반 시각](../logs/cpu-proc100-d/app.log#L41) | 확인 |
| 과점유 방지 동작 | [SIGTERM 종료](../logs/cpu-proc100-d/termination.txt)와 [별도 실행의 자체 발신](../logs/cpu-signal-trace/signal.log). 앱 내부의 Watchdog 명칭은 로그에 없다. | 동작 확인 |
| CPU_MAX_OCCUPY 비교 | [10%에서 85초 관측 후 중지](../logs/cpu10/)와 [100%에서 약 24초 후 종료](../logs/cpu100/) | 확인 |
| 교착 시 PID와 자원 정체 | [작업 PID 4201](../logs/deadlock-on/monitor.log#L729), [스레드 대기 위치](../logs/deadlock-on/threads.log#L518) | 확인 |
| 마지막 로그와 순환 대기 | [락 획득 35~36행과 요청 40·42행](../logs/deadlock-on/app.log#L35)을 같은 작업자끼리 연결 | 확인 |
| MULTI_THREAD_ENABLE 비교 | [true](../logs/deadlock-on/)에서 대기 이후 기록 중단, [false](../logs/cpu10/app.log#L126)에서 작업 지속 | 관측 구간 내 확인 |

## §4.1 · 실행 전제

[run_case.sh](../run_case.sh)에 설정한 값이 앱에서 실제로 적용됐는지 부팅 출력까지 확인한다. 아래는 실행에 사용한 값으로, 허용 범위의 모든 입력을 시험한 결과는 아니다.

| 항목 | 설정 및 확인 근거 |
|---|---|
| 일반 계정과 실행 경로 | [부팅 로그](../logs/oom50/app.log#L2)에서 UID 501 확인. 실행별로 `AGENT_HOME` 아래 `upload_files`, `api_keys`, `logs`를 생성한다. |
| 업로드·인증·로그 | `AGENT_UPLOAD_DIR`, `AGENT_KEY_PATH`, `AGENT_LOG_DIR`를 각각 지정한다. [앱 검사](../logs/oom50/app.log#L5)에서 필수 환경변수, `secret.key` 내용과 로그 쓰기 권한을 확인했다. |
| 네트워크 | `AGENT_PORT=15034`로 설정했다. [별도 리슨 확인](../logs/listener-check.txt)에서 `0.0.0.0:15034`가 보인다. |
| 메모리 50~512MB, CPU 10~100% | [50MB](../logs/oom50/settings.txt), [150MB](../logs/oom150/settings.txt), [512MB·10%](../logs/cpu10/settings.txt), [512MB·100%](../logs/cpu100/settings.txt) 확인 |
| 멀티스레드 설정 | [true](../logs/deadlock-on/settings.txt)와 [false](../logs/cpu10/settings.txt) 확인 |

## §3 및 §5~7 · 학습 목표와 제약

- **§3** · 메모리 구조, CPU 경쟁, 교착 진단, 증거 전달은 [원문 질문과 답변](peer-review-study-guide.md)을 활용해 시연한다.
- **§5** · 스케줄링 알고리즘 추론은 보너스이므로 이 표의 필수 항목에서 제외했다.
- **§6~7** · Ubuntu에서 제공 바이너리를 실행하고 [셸 관제](../monitor.sh), [Python 표준 라이브러리와 /proc](../proc_cpu_probe.py), 신호 추적으로 관찰했다. 바이너리를 디컴파일하거나 내부 코드를 분석하지 않았다.
