# B4-2 장애 관측

상태: **실행 증거 검증 완료**. 실제 실행을 기록하며 과제 완료를 의미하지 않는다.

Ubuntu 22.04 ARM64 전용 VM에서 제공된 ARM64 바이너리를 일반 사용자로 실행했다. 각 실행의 설정·시각·앱 로그·프로세스 관측은 `logs/`에 둔다. 관측 시간 초과로 중지한 경우 이를 종료 결과에 명시한다. VM과 바이너리는 Git에 포함하지 않는다.

## 문서 안내

- [작업 보고서](work-report.md)에서 세 실험의 조건과 결과를 비교한다.
- [강의 자료](lesson.md)로 관측 원리를 익힌 뒤 [동료 평가 가이드](peer-review-study-guide.md)의 20개 질문을 연습한다. 직전 복습에는 [요약표](peer-review-study.md)를 사용한다.
- [검증 계획](verification-plan.md)은 평가 항목별 확인 방법을, [명세 대조표](requirements-checklist.md)는 요구사항별 증거와 남은 한계를 정리한다.

## 처음 로그를 읽을 때

먼저 어떤 현상을 설명하려는지 정하고 해당 실행 폴더를 연다. 같은 설정으로 여러 번 실행했기 때문에 폴더 이름까지 기록해야 시각과 PID를 다시 찾을 수 있다.

| 확인할 질문 | 함께 읽을 기록 | 판단할 때 주의할 점 |
|---|---|---|
| 한도를 올린 뒤 얼마나 더 실행됐는가? | [50MB](../logs/oom-monitor-50/)와 [150MB](../logs/oom-monitor-150/)의 설정과 시작·종료 시각 | 같은 날 같은 방법으로 수집한 두 실행을 비교한다. |
| CPU가 오른 순간에 앱도 반응했는가? | [짧은 구간 표본](../logs/cpu-proc100-d/proc-cpu.csv)과 [앱 로그](../logs/cpu-proc100-d/app.log) | CSV의 첫 열은 시작 후 경과 초다. 앱의 시계 시각과 비교하려면 시작 시각에 더한다. |
| 실행 중인 작업이 실제로 진전됐는가? | [대기 로그](../logs/deadlock-on/app.log)와 [스레드 기록](../logs/deadlock-on/threads.log) | PID가 남아 있어도 처리 완료 기록이 늘지 않을 수 있다. 마지막으로 확보한 자원과 다음 요청을 찾는다. |

예를 들어 [cpu10](../logs/cpu10/)에서는 `settings.txt`로 조건을 확인하고 `app.log` 끝에서 작업이 이어졌는지 본다. 마지막으로 `termination.txt`를 읽으면 85초 뒤 관측기가 중지했다는 사실을 알 수 있다. 이 순서로 읽으면 종료 코드 143을 앱의 장애로 오해하지 않는다.

## 출처와 참고

제공 앱은 백예진 자료에 포함된 `agent-app-leak.zip`의 ARM64 파일이다. 두 참고 자료의 장애별 보고서와 설정·앱 로그·관제 로그·결과를 나누는 증거 구조를 참고했다. 이상원 자료의 짧은 간격 CPU 표본 아이디어를 참고해 0.1초 단위의 별도 커널 시간 측정을 작성하고 실제로 실행했다. 아래 증거는 이 작업에서 직접 수집한 것이며 참고자의 실행 결과가 아니다. 바이너리를 디컴파일하지 않았다.

## 보고서

- [메모리 누수와 보호 종료](reports/oom.md)
- [CPU 과점유](reports/cpu.md)
- [교착 상태](reports/deadlock.md)

학습자 본인의 설명 능력은 아직 확인하지 않았다.

세 보고서에 평가 기준이 허용하는 로그 발췌를 첨부했다. CPU 보고서는 같은 실행의 작업 PID, 시각, 커널 CPU 표본, 앱 임계 위반과 SIGTERM 종료 기록을 연결한다.

`python3 tests/check_complete.py`는 세 장애 보고서와 자동으로 확인할 수 있는 원본 증거를 점검한다. 전체 제출 요구사항은 [명세 대조표](requirements-checklist.md)에서 확인한다.

## 재실행과 남은 조건

이 작업 디렉터리에서 아래 명령으로 기존 전용 VM과 관측 스크립트를 사용한다. 실행은 포트 15034를 사용하므로 앞선 앱이 종료된 상태에서 순서대로 실행한다. 관측 시간 초과는 앱의 자체 종료가 아니다.

```bash
export LIMA_HOME="$PWD/.lima"
limactl start b42
limactl copy run_case.sh observe_case.sh monitor.sh b42:/tmp/
limactl shell b42 -- bash -lc 'bash /tmp/observe_case.sh cpu-retry 512 100 false 85'
limactl copy -r b42:/home/hyun.guest/logs/cpu-retry ./logs/
python3 tests/check_complete.py
```

위 예시는 일반 관제 실행이다. 0.1초 CPU 표본이 필요하면 앞선 실행이 끝난 뒤 다음 명령을 사용한다. 두 방식 모두 새 실행 이름을 사용한다. 일반 관측기는 같은 이름을 재사용하면 일부 파일을 덮어쓰고 관제 로그에는 이어 쓴다.

```bash
limactl copy proc_cpu_probe.py b42:/tmp/
limactl shell b42 -- bash -lc 'chmod +x /tmp/run_case.sh && python3 /tmp/proc_cpu_probe.py cpu-short-retry 100 85 0.1'
limactl copy -r b42:/home/hyun.guest/logs/cpu-short-retry ./logs/
```

자동 검사는 기존 사례 이름을 사용하므로 새 결과는 [가이드](peer-review-study-guide.md)의 경로를 바꿔 직접 대조한다.

재실행 전에 제공 ARM64 바이너리가 VM의 `/tmp/agent-leak-app-arm64`에 있는지 확인하고, 없으면 제공 압축 파일에서 다시 준비한다. 제출은 이 보고서와 원본 로그가 포함된 GitHub 저장소 링크 또는 PDF를 사용한다. 제출 링크: https://github.com/cauchy-P/codyssey-b4-2-incident-analysis 새로운 실행은 별도 폴더에 보존하고 판정 로직과 보고서를 그 결과에 맞게 검토한다.
