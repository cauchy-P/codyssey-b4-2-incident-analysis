# 동료 평가 실습 · 원본에서 근거 찾기

독립작업 폴더에서 실행한다. 피평가자는 먼저 명령 결과를 해석하고, 평가자는 각 실습의 추가 질문으로 판단 근거를 확인한다. 수치가 낯설면 [측정값 해석](lesson.md)을 참고한다.

## 실습 1 · 메모리 한도와 생존 시간

```bash
for run in oom-monitor-50 oom-monitor-150; do
  d="logs/$run"
  cat "$d/settings.txt" "$d/start.txt" "$d/end.txt"
  grep -E 'Current Heap|MemoryGuard' "$d/app.log"
  tail -n 3 "$d/monitor.log"
done
```

**해석** · 두 실행의 CPU와 멀티스레드 설정이 같은지 먼저 본다. 종료 대상 PID와 관제 출력의 자식 PID를 연결한다. 생존 시간은 첫 힙 로그부터가 아니라 실행 시작부터 계산해 약 6초와 17초다.

**추가 질문** · 한도를 높인 뒤에도 같은 보호 종료가 발생했다. 누수가 해결됐는지를 검증하려면 어떤 기록을 더 수집해야 할까? [메모리 분석](reports/oom.md)

## 실습 2 · CPU 상승과 신호 발신자

```bash
d=logs/cpu-proc100-d
cat "$d/start.txt"
tail -n 3 "$d/proc-cpu.csv"
tail -n 2 "$d/app.log"
cat "$d/termination.txt"
head -n 3 logs/cpu-signal-trace/signal.log
```

**해석** · CSV의 경과 초를 시작 시각에 더하면 58.26% 표본이 앱의 임계 위반 직전에 놓인다. 마지막 명령은 다음 날 별도 실행의 기록이다. PID 29880의 자체 종료를 확인할 수 있지만 PID 1401 실행의 발신자까지 알 수는 없다.

**추가 질문** · 앱은 54.08%를 기록했는데 커널 시간으로 계산한 값은 58.26%다. 두 수치가 같아야 하는가? [CPU 분석](reports/cpu.md)

## 실습 3 · 대기 관계 복원

```bash
sed -n '35,42p' logs/deadlock-on/app.log
tail -n 3 logs/deadlock-on/monitor.log
tail -n 3 logs/deadlock-on/threads.log
tail -n 4 logs/cpu10/app.log
```

**해석** · 작업자별로 획득한 락과 요청한 락을 묶으면 1은 A → B, 2는 B → A다. 관제 기록에서 PID 4201의 생존을 확인하고 멀티스레드를 끈 실행에서 작업이 이어지는지 비교한다.

**추가 질문** · 앱 로그 없이 `ps -L`만으로 이 순환 관계를 증명할 수 있을까? [교착 분석](reports/deadlock.md)

## 운영 상황으로 확장하기

[평가 가이드](peer-review-study-guide.md) 항목 4에서는 제안이 유효한 조건과 검증 방법을 함께 설명한다.

| 문항 | 먼저 판단할 것 | 답변에 포함할 근거 |
|---|---|---|
| 4-1 | 경보를 보내도 대응할 시간이 남는가? | 측정 주기, 증가율, 한도까지 남은 시간 |
| 4-2 | 어떤 서비스에서 피해가 큰가? | 영향 범위, 장애 탐지 가능성, 예방책 |
| 4-3 | 자원 고갈과 요청 정체 중 어느 쪽이 급한가? | 증거 보존, 격리·우회 순서, 복구 확인 지표 |
| 4-4 | 어떤 코드 경로를 조사할 것인가? | 변경 전후 동일 부하에서 재발 여부 |
| 4-5 | 기존 증거로 답할 수 없는 질문은 무엇인가? | 동일 실행의 PID·시각·신호 기록 수집 계획 |
