# QUESTIONS

> 구현 중 spec이 애매하거나 모순이면 **멈추고 여기에 적는다.** 답이 정해지면 spec을 고치고 `CHANGELOG.md`에 남긴 뒤 이 항목을 닫는다.

형식:

```
 ## Q<번호> (YYYY-MM-DD, P<n>, 작성자) [OPEN | CLOSED]
 - 문서/절:
 - 질문:
 - 제안:
 - 결정:
```

## Q1 (2026-11-11, P2 → P4, HJJ) [OPEN — LJH 확인 필요]
- 문서/절: `01-conventions` 5절, I6
- 질문: P03 core는 store 다음 clock (data 단계)에 HTRANS = NONSEQ, HWRITE = 0으로 다음 명령의 ALU 결과를 주소로 낼 수 있다. 그 주소가 flash 범위면 5절 읽기 규칙상 진짜 읽기로 보여 page가 열리고 tR만큼 멈출 수 있다 (예: `sw t0,0(a0); addi a0,a0,4`)
- 제안: data는 정확하고 WRITE는 측정하지 않으므로 (A6) 동작 문제는 아니다. T4.1에서 실제 core로 이 경우를 확인하고, 문제가 되면 flash 쓰기 loop가 느린 것만 기록한다
- 결정:

## Q2 (2026-11-11, P6 → P5/T6.0, HJJ) [OPEN — LJH 확인 필요]
- 문서/절: experiments E1, P6 CSV 형식
- 질문: E1 (T5.0 / T6.0) CSV 형식이 정해져 있지 않다
- 제안: T6.0도 P6 공통 열 (`P6-host.md` CSV 형식)로 `results/E1_*.csv`를 쓴다. 그러면 `python -m isp.run exp E1`이 요약 (`E1_summary.csv`)과 MS1 그림을 바로 만든다. B_L = bytes_rx / (T_e2e − t_pc) (host 시계만)
- 결정:

## Q3 (2026-11-11, P6, HJJ) [CLOSED]
- 문서/절: I1, experiments E7, E10
- 질문: I1에 baud 변경 명령과 단계별 cycle 보고가 없다
- 결정: E7은 bitstream마다 baud 하나로 실행해 `E7_baud<baud>.csv`로 저장. E10은 END cycle을 tR = npages·TR, DMA = passes·PAGE_WORDS·npages, UART = t_tx, 나머지 = 계산 + FW로 나눈다. 단계별 counter가 꼭 필요해지면 I1 확장을 따로 제안

## Q4 (2026-11-11, P3, HJJ) [CLOSED]
- 문서/절: I2 1절 SUM vs 3절
- 질문: SUM은 "마지막으로 끝난 pass의 SUM"인데 3절은 ARM에서 0으로 만들고 누적한다
- 결정: 3절을 따른다. BUSY 중 읽으면 누적 중인 값. Firmware는 DONE 뒤에만 읽으므로 영향 없음

## Q5 (2026-11-11, P6, HJJ) [CLOSED]
- 문서/절: I1 5절 error 판정 순서
- 결정: WRITE에서 LEN 자체가 틀리면 (data < 4 byte, 4의 배수 아님) BAD_LEN, offset / 정렬 / 범위는 BAD_RANGE. DETECT는 exec → BAD_PARAM, 범위 → BAD_RANGE, mode / K / tau / coef → BAD_PARAM (마지막은 ISP exec만) 순서. P5도 이 순서를 따르면 P6 test (`fake_device.py`)와 같다
