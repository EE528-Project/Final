# 12/2 16:40 – 12/3 22:00 자동화 요약 (branch `tmp`)

앞 요약은 `tmp/me/paper/1202-autorun-summary.md`. 기록은 `SPEC/CHANGELOG.md`, 규칙은 `SPEC/experiments.md` (X103–).

## 0. 한 줄 결론

(진행 중)

## 1. 흐름

| 시각 | 일 | 결과 |
|---|---|---|
| 12/2 16:20 | site 단위 독립 flight call data 다시 검색 | 쓸 수 있는 것 없음: Nighthawk (audio 비공개), Osterhaus 2025 Dryad (검출기 출력뿐, 조명 연구), Israel flyway Zenodo 20845361 (BirdNET 검출 3 s clip, 모든 call label 아님). 받은 것은 metadata · zip central directory뿐 |
| 12/2 16:30 | X103 규칙 (clock gating 넣은 sky130 post-layout 전력, 현재 RTL) | 예측 G1–G5 고정, regression 122/0 두 build, commit 5f3908c; par4 P&R 시작 |
| 12/2 17:00 | **방향 전환 (정진님):** 문제부터, 1단 범용인데 신호 하나는 이상함, 신호 저널보다 아키텍처 · on-device | ARGUMENT 19절: 문제 (raw 전송 불가, 녹음 뒤 여러 질의, 칩 설계 때 신호 모름) → 병목 사슬 → 평가 E-A (같은 공정 RV32IM core 기준선, X105) · E-B (X103) · E-C (신호 묶음 최악값) · E-D (설계 공간) · E-E (bit-exact); venue는 E-A · E-B 뒤 TVLSI / TCAS-I 또는 IoT-J |

## 2. download

- 12/2 16:20: Zenodo · Dryad metadata JSON과 zip central directory (합계 1 MB 미만)
