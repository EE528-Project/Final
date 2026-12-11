# Final talk script (12/16 수 09:30, 팀당 8분, English)

12/6 공지 (`../NOTICE_1216.md`): 8분을 넘긴 내용은 평가하지 않는다. 본편 목표 **7:45** (8분 안), FPGA 영상 14초 (2배속)는 맨 끝 S14에서 YouTube 링크로

- `HJJ_script.md`: 정진 구간 전체 대본 (S19 → S20 → S06 → S02 → S07 → S08 → S09 → S21, 3:30)
- `LJH_script_spec.md`: 지환님 구간 대본 spec (S01, S03 → S05 → S04 → S18, S10 → S14, 3:55 + 표지 0:15; S15는 backup B30로). 꼭 들어갈 내용과 넘김 문장만 정하고, 나머지 말은 자유
- `LJH_script.md`: 지환님 구간 대본 (12/9, spec의 Must와 넘김 문장을 지켜 화면 글 순서로 쓴 것; 장마다 단어 수, 시간이 밀릴 때, 발음, backup 답변 포함)
- slide 내용과 숫자의 기준은 `../spec.py`와 `../SLIDES.md`, 형식 규칙은 `../PPT_SPEC.md`

## 공통 규칙

- 말하는 속도는 분당 약 130단어로 잡는다 (30 s ≈ 65 단어). 장마다 시간은 `spec.py`의 `sec`
- 숫자는 slide에 있는 숫자만 말한다. slide에 없는 숫자를 새로 말하지 않는다
- 내부 표기 (S1 / S2 / R, 실험 번호, 'stitched', 'host model', 'read bound')는 말하지 않는다. 'first', 'novel'도 쓰지 않는다
- 'fixed start'는 '조회의 시작이 고정된다'는 뜻이 아니다. 고정되는 것은 page k의 warm-up이 시작하는 page c(k)이다
- 앞 page로 warm-up한 뒤 다음 page에서 검출하는 것은 선행연구 (Belletti 2015)에도 있다. 우리 차이는 시작 page가 page 번호만으로 정해져서 모든 조회에서 같다는 것이다
- 넘김 문장은 정해진 대로 말해서, 다음 발표자가 바로 이어받을 수 있게 한다

## PACT 약자 (S01에서 소개하고, 정진 구간 S02에서 각 설계 장과 다시 잇는다)

| 글자 | 뜻 | 말로 풀면 | 보여주는 장 |
|---|---|---|---|
| P | Page-aligned starts | 각 page의 warm-up이 page 번호로 정해진 page에서 시작한다 | S07 |
| A | Answers repeat | 같은 page는 어느 조회에서든 같은 event를 낸다 | S12 |
| C | Certified fewest reads | 조회 하나가 읽는 page 수의 하한을 증명했다 | S08 |
| T | Triggers in hardware | trigger를 flash 옆 datapath가 돌린다 | S09, S21, S10 |
