# Final 발표 + ESL 초안 (branch `hjj-final`, HJJ, 2026-11-29)

LJH의 PhD 마감 (12/6) 때문에 HJJ가 LJH 담당 부분 (S05 HW, S07 SOTA 비교)까지 포함해 전부 만든 판이다. `hjj`와 `main`, LJH의 `paper/esl_paper_overleaf/`는 건드리지 않았다.

| 파일 | 내용 |
|---|---|
| `SLIDES.md` | slide별 spec (메시지, 숫자 출처) |
| `build_final.py` | slide 내용 + 영어 script를 담은 생성 script → `final_16.pptx`, `SCRIPT.md` |
| `final_16.pptx`, `final_16.pdf` | 발표 자료 (18쪽: 본 발표 S01–S10, backup B0–B6, References) |
| `SCRIPT.md` | 영어 발표 script (S02–S09 약 570 단어, 약 4:05) |
| `check_final.py` | 자동 점검 C1–C7 (20 pt 이상, 글꼴, placeholder 없음, 숫자 = results/, 배치, PDF, script 길이, 논문 4쪽 이하) |
| `Makefile` | 전체 build |
| `../../paper/esl_v3/paper.tex`, `paper.pdf` | ESL 초안 (IEEEtran, 3쪽) |

## 사용법

```
make -C slides/final            # 그림 -> pptx -> pdf -> 논문 -> 점검
make -C slides/final FULL=1     # X6b, X15 계산까지 다시 (약 4분, 2 process)
make -C slides/final check      # 점검만
```

점검이 하나라도 실패하면 make가 실패한다. 숫자를 바꾸려면 `results/`를 다시 만들고 `make`만 다시 돌린다.

## 남은 것 (사람이 해야 함)

- SoC vs MCU energy 측정 (E4): board 연결 필요. 지금은 datasheet 추정 + E10 cycle 측정만 있다 (B6, 논문 Limitations에 명시)
- 그림 안 글자는 20 pt 점검 대상이 아니다 (이미지). 발표장에서 읽히는지 리허설 때 확인
- 자기완결 page (H = 0)는 data format 변경이라 구현하지 않았다 (`defs.py`, interfaces는 HJJ + LJH 합의 필요)
- 인용 중 원문을 직접 열지 못한 것: StonesDB, Du 2004, iSSD (서지 정보만)
