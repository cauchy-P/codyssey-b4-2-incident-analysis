# [Bug] 메모리 사용 증가 후 보호 종료

## 현상과 재현

전용 Ubuntu VM에서 스레드 비활성화와 CPU 한도 100%를 공통 조건으로 두고 메모리 한도를 50MB와 150MB로 각각 실행했다. 두 실행 모두 앱이 자체 MemoryGuard 제한 도달을 기록한 뒤 종료했다.

## 증거와 결과

2026-12-12 앱 로그에서 MemoryGuard가 한도 도달과 종료 대상 PID를 기록했다.

| 한도 | 시각 (한국 시간) | 로그 발췌 |
|---|---|---|
| 50MB | 15:16:56.705 | `Memory limit exceeded (50MB >= 50MB)`, `Self-terminating process 2213` [앱 로그](../evidence/oom50/app.log#L32) |
| 150MB | 15:18:06.933 | `Memory limit exceeded (150MB >= 150MB)`, `Self-terminating process 2307` [앱 로그](../evidence/oom150/app.log#L36) |

- [50MB 실행](../evidence/oom50/): 힙 25MB에서 50MB로 증가한 뒤 제한 초과와 종료 대상 PID를 기록한다. 시작부터 종료까지 약 5초, 종료 상태 137이다.
- [150MB 실행](../evidence/oom150/): 25MB 단위로 150MB까지 증가한 뒤 제한 초과를 기록한다. 시작부터 종료까지 약 18초, 종료 상태 137이다.
- 각 `monitor.log`는 런처와 자식 PID의 실제 CPU, 메모리 비율과 RSS를 수집한다. 초 단위 시간 차이이므로 시간은 근사치다.

2026-12-13에는 `monitor.sh`로 두 조건을 다시 관측했다. 아래 RSS는 각 작업 PID의 첫·마지막으로 기록된 표본이며 앱의 힙 수치와 별개다.

| 메모리 한도 | 작업 PID | RSS 처음 → 마지막 (KiB) | 시작~종료 | 결과 |
|---|---:|---:|---:|---|
| 50MB | 29910 | 16,676 → 42,460 | 약 6초 | 17:02:48.758에 MemoryGuard 종료, 상태 137 [관제](../evidence/oom-monitor-50/monitor.log) · [앱 로그](../evidence/oom-monitor-50/app.log#L32) |
| 150MB | 29984 | 16,676 → 144,892 | 약 17초 | 17:03:06.778에 MemoryGuard 종료, 상태 137 [관제](../evidence/oom-monitor-150/monitor.log) · [앱 로그](../evidence/oom-monitor-150/app.log#L36) |

## 원인과 조치

앱이 기록한 힙이 설정된 한도에 도달했고 MemoryGuard 종료 메시지와 종료 상태가 뒤따랐다. 한도를 올리면 관찰된 생존 시간은 늘었지만 근본 해결이 아니다. 내부 구현은 확인하지 않았으므로 메모리 증가 원인을 소스 수준에서 단정하지 않는다.
