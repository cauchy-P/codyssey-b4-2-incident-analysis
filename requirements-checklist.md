# B4-2 명세 필수 요구 대조

기준: [미션 명세](../미션%20명세.md)의 각 절. `통과`는 연결된 실제 증거 범위에서 확인, `실패`는 요구와 실제 결과가 다름, `미확인`은 실행·증거가 부족함을 뜻한다. 보너스 §5는 제외한다. 이 표는 평가 기준 체크리스트를 대체하지 않는다.

| 명세 위치 | 개별 필수 요구 | 검증 방법과 실제 증거 | 상태 |
|---|---|---|---|
| §2 제출 | PDF 또는 GitHub Repository 링크로 제출 | [공개 GitHub 저장소](https://github.com/cauchy-P/codyssey-b4-2-incident-analysis) | 통과 |
| §2.1 | OOM 이슈 형식 보고서 | [OOM 보고서](reports/oom.md) 확인 | 통과 |
| §2.1 | CPU 이슈 형식 보고서 | [CPU 보고서](reports/cpu.md) 확인 | 통과 |
| §2.1 | Deadlock 이슈 형식 보고서 | [Deadlock 보고서](reports/deadlock.md) 확인 | 통과 |
| §2.1 | 각 보고서에 발생 현상 | 세 보고서의 현상 절 확인 | 통과 |
| §2.1 | 각 보고서에 재현 경로와 객관적 증거 | [OOM](reports/oom.md), [CPU](reports/cpu.md), [Deadlock](reports/deadlock.md)에서 실행별 설정·로그 연결 | 통과 |
| §2.1 | 각 보고서에 기술적 근본 원인 | 앱 내부의 메모리 증가 구현은 확인되지 않아 [OOM](reports/oom.md), [CPU](reports/cpu.md)에 한계 명시 | 미확인 |
| §2.1 | 각 보고서에 환경변수 등 조치와 결과 | 세 보고서의 조건 변경과 전후 결과 확인 | 통과 |
| §2.1 | 각 보고서에 Before & After | [OOM](reports/oom.md), [CPU](reports/cpu.md), [Deadlock](reports/deadlock.md) 비교 | 통과 |
| §2.2 | 각 보고서 제목에 장애 유형·요약 | 세 보고서 `[Bug]` 제목 확인 | 통과 |
| §2.2 | 현상·발생 조건 설명 | 세 보고서와 각 증거의 settings·start 확인 | 통과 |
| §2.2 | monitor.sh 관제 데이터 | [monitor.sh](monitor.sh)의 [50MB](evidence/oom-monitor-50/monitor.log)·[150MB](evidence/oom-monitor-150/monitor.log) 실행 기록 | 통과 |
| §2.2 | 프로그램 실행 로그 핵심 구간 | 세 보고서가 각 `app.log` 연결 | 통과 |
| §2.2 | 시스템 도구 결과 | [CPU top](evidence/cpu100-top/top.log), [프로세스](evidence/deadlock-on/monitor.log), [스레드](evidence/deadlock-on/threads.log) | 통과 |
| §2.2 | 증거에 기반한 원인과 OS 원리 설명 | 세 보고서 및 [강의 자료](lesson.md); 앱 내부 CPU 수치 계산법은 미확인 | 미확인 |
| §2.2 | 환경변수 조정과 전후 결과 | 각 증거 폴더의 settings·시각·종료 사유와 보고서 대조 | 통과 |
| §2.3 OOM | monitor.sh로 메모리 상승 수치 | [50MB](evidence/oom-monitor-50/monitor.log)·[150MB](evidence/oom-monitor-150/monitor.log) 작업 PID별 RSS 상승 | 통과 |
| §2.3 OOM | 종료 직전·직후 핵심 로그 | [oom50 앱 로그](evidence/oom50/app.log), [종료 상태](evidence/oom50/termination.txt) | 통과 |
| §2.3 OOM | MEMORY_LIMIT 변경 전후 2회 이상 | [50MB](evidence/oom50/), [150MB](evidence/oom150/) 시각과 로그 | 통과 |
| §2.3 CPU | CPU 급상승 구간 증거 | [보고서의 로그 발췌](reports/cpu.md#증거)에서 같은 실행의 시각·작업 PID·[0.1초 관제 수치](evidence/cpu-proc100-d/proc-cpu.csv)·종료 기록 연결 | 통과 |
| §2.3 CPU | 종료 로그 | [임계 위반](evidence/cpu-proc100-d/app.log)과 [SIGTERM 종료](evidence/cpu-proc100-d/termination.txt); [별도 추적](evidence/cpu-signal-trace/signal.log)에서 자체 SIGTERM 확인 | 통과 |
| §2.3 CPU | CPU_MAX_OCCUPY 변경 전후 비교 | [10%](evidence/cpu10/) 관측자 종료와 [100%](evidence/cpu-proc100-d/) 앱 종료 구분 | 통과 |
| §2.3 Deadlock | PID 존재 | [실행 시계열](evidence/deadlock-on/monitor.log) | 통과 |
| §2.3 Deadlock | CPU·MEM 정체의 스레드 증거 | [ps -L](evidence/deadlock-on/threads.log), [자원 시계열](evidence/deadlock-on/monitor.log) | 통과 |
| §2.3 Deadlock | 마지막 WAITING/BLOCKED 로그 | [앱 로그](evidence/deadlock-on/app.log) | 통과 |
| §2.3 Deadlock | 스레드·락 대기 추론 근거 | [앱 로그](evidence/deadlock-on/app.log)의 양방향 보유·대기와 [보고서](reports/deadlock.md) | 통과 |
| §4.1 준비 | 일반 사용자로 실행 | [부팅 로그](evidence/oom50/app.log) 계정 확인 | 통과 |
| §4.1 준비 | AGENT_HOME 지정 | [실행 스크립트](run_case.sh), [부팅](evidence/oom50/app.log) | 통과 |
| §4.1 준비 | AGENT_PORT=15034 | [스크립트](run_case.sh), [리슨 로그](evidence/oom50/app.log) | 통과 |
| §4.1 준비 | upload_files 경로 존재·지정 | [스크립트](run_case.sh), [부팅 체크](evidence/oom50/app.log) | 통과 |
| §4.1 준비 | api_keys 디렉토리 경로 존재·지정 | [스크립트](run_case.sh), [부팅 체크](evidence/oom50/app.log) | 통과 |
| §4.1 준비 | 로그 디렉토리 존재·쓰기 가능 | [부팅 체크](evidence/oom50/app.log) | 통과 |
| §4.1 준비 | MEMORY_LIMIT 정수 50~512 | [50](evidence/oom50/settings.txt), [150](evidence/oom150/settings.txt), [512](evidence/cpu10/settings.txt) 실행 | 통과 |
| §4.1 준비 | CPU_MAX_OCCUPY 정수 10~100 | [10](evidence/cpu10/settings.txt), [100](evidence/cpu-proc100-d/settings.txt) 실행 | 통과 |
| §4.1 준비 | MULTI_THREAD_ENABLE 허용 불리언 | [false](evidence/cpu10/settings.txt), [true](evidence/deadlock-on/settings.txt) 실행 | 통과 |
| §4.1 준비 | secret.key 존재·지정 내용 | [앱 부팅 체크](evidence/oom50/app.log)가 올바른 키 확인을 보고 | 통과 |
| §4.1 준비 | 0.0.0.0:15034 바인딩 | [VM의 리슨 소켓 확인](evidence/listener-check.txt)에서 앱이 0.0.0.0:15034에 바인딩된 것을 확인 | 통과 |
| §4.2 OOM | monitor.sh로 실제 메모리 증가 관측 | [관제 로그](evidence/oom-monitor-150/monitor.log)에서 작업 PID 29984의 RSS가 16,676에서 144,892 KiB로 증가 | 통과 |
| §4.2 OOM | MemoryGuard 종료 근거 식별 | [앱 로그](evidence/oom150/app.log)와 [종료 결과](evidence/oom150/termination.txt) | 통과 |
| §4.2 OOM | MEMORY_LIMIT 증가 후 생존 시간 증가 | [50](evidence/oom50/) 약 5초, [150](evidence/oom150/) 약 18초 | 통과 |
| §4.3 CPU | 대상 프로세스의 CPU 급상승 식별 | [0.1초 실제 자식 PID 표본](evidence/cpu-proc100-d/proc-cpu.csv), [검증](tests/check_cpu_probe.py) | 통과 |
| §4.3 CPU | Watchdog 보호 종료 입증 | 임계 위반 직후 앱이 자신에게 SIGTERM을 보낸 것을 [신호 추적](evidence/cpu-signal-trace/signal.log)에서 확인. 내부 구성 요소 이름은 미확인. [보고서](reports/cpu.md) | 통과 |
| §4.3 CPU | CPU_MAX_OCCUPY 조정 후 종료·생존 비교 | [10%](evidence/cpu10/), [100%](evidence/cpu-proc100-d/) | 통과 |
| §4.4 Deadlock | PID 존재·CPU/MEM과 로그 정체 | [실제 관측](evidence/deadlock-on/monitor.log), [앱 로그](evidence/deadlock-on/app.log) | 통과 |
| §4.4 Deadlock | 마지막 로그로 순환 대기 추론 | [실제 앱 로그](evidence/deadlock-on/app.log), [보고서](reports/deadlock.md) | 통과 |
| §4.4 Deadlock | 멀티스레드 설정 전후 비교 | [true](evidence/deadlock-on/), 같은 메모리·CPU의 [false](evidence/cpu10/) | 통과 |
| §6 환경 | 제공 바이너리를 실행 가능한 Linux | [부팅 로그](evidence/oom50/app.log), [환경 설명](README.md) | 통과 |
| §6 제약 | 바이너리 디컴파일·역분석 금지 | 실행·OS 관측만 사용한 [출처 설명](README.md); 내부 구현은 추정하지 않음 | 통과 |
| §7 도구 | Linux 표준 명령어·라이브러리 사용 | [관측 스크립트](observe_case.sh), [CPU 수집](proc_cpu_probe.py) | 통과 |

§3 학습 목표의 설명 가능 여부는 [동료 평가 자료](peer-review-study.md)로 준비했으며 학습자 확인 전 미확인이다. 제출 링크는 [공개 GitHub 저장소](https://github.com/cauchy-P/codyssey-b4-2-incident-analysis)다.
