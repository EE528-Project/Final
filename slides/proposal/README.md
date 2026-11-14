# Proposal 발표 자료 (Team 16)

proposal 발표 (5분, 영어) 자료를 둘이 나눠 만들기 위한 폴더. SPEC처럼 **문서가 기준**이고 pptx는 문서를 따른다.

| 파일 | 내용 |
|---|---|
| `README.md` | 가이드라인, 작업 규칙, 제출 전 확인 (이 문서) |
| `SLIDES.md` | slide별 spec: 담당, 시간, 핵심 메시지, 보여줄 것, 말할 것, 재료, Done when |
| `proposal_16.pptx` | 발표 자료. slide 오른쪽 아래 표시 (`S05 · HJJ · 0:30`)의 ID가 `SLIDES.md`의 ID와 같다 |
| `proposal_16.pdf` | pptx를 PDF로 내보낸 것 (미리보기, 마지막에는 제출 파일). pptx를 고쳐 push할 때 같이 다시 내보낸다 |

일정: proposal 업로드 **11/18 (수) 10:00**, 파일 이름 `proposal_16.pdf`. 원래 계획: `tmp/me/ppt_plan.txt` (HJJ local)

## 1. 가이드라인

- 애니메이션을 넣어도 **마지막 모습에서 가려진 것이 없게** 한다 (제출 PDF로 평가)
- 양식: CAMEL template (`camel_base_ver2.pptx`), **맑은 고딕**, 글자 **20pt 이상**
- **slide 하나 = 핵심 메시지 하나.** 다이어그램도 메시지 하나. 여러 slide에 걸쳐 메시지 하나를 전달하는 것은 된다
- 연구실 미팅 / top-tier 학회 Oral 발표처럼: 제목 아래 key message 한 문장, 그림이 그 문장을 증명한다
- slide 글은 영어, 이 폴더의 문서는 한국어 (전문용어 영어). 식을 쓰면 모든 기호의 뜻을 slide에 적는다

## 2. 작업 규칙

1. **핵심 메시지를 먼저 합의한다.** `SLIDES.md`의 각 slide `핵심 메시지` 줄에 상태를 적는다: `초안` → `합의 (날짜)`. 합의된 메시지를 바꾸려면 상대에게 먼저 말한다
2. **자기 slide만 고친다.** 담당은 `SLIDES.md` 1절 표. 공동 slide (S01, R)는 1절에 적힌 정리 담당이 고친다
3. **pptx는 한 번에 한 사람만 고친다.** binary라 git이 합쳐 주지 못한다. 순서:
   - 시작 전 `git pull`, 카톡에 "ppt 수정 시작"
   - 끝나면 바로 commit + push, 카톡에 "ppt 수정 끝"
   - 겹쳤으면 늦게 push하는 사람이 상대 파일을 받고 자기 수정을 다시 넣는다
4. slide를 추가하거나 순서를 바꾸면 `SLIDES.md`를 같이 고친다 (ID는 바꾸지 않고, 새 slide는 새 ID)
5. **담당 표시 (`S05 · HJJ · 0:30`)는 작업 중에는 유지하고 제출 직전에 지운다.** shape 이름이 `Owner tag (delete before submit)`이다. 제목 아래 `Key message:` 줄은 메시지를 slide에 쓰는 자리이므로, 마지막에 그 문장만 남긴다
6. 그림과 숫자는 repo의 결과 파일 (`results/`, `host/realdata/figs/`)에서 가져오고, `SLIDES.md`의 재료 칸에 경로를 적는다. 다른 곳의 숫자는 출처를 References에 넣는다
7. commit message 끝에 `[slides]`

## 3. 제출 전 확인 (Done when)

- [ ] `SLIDES.md`의 모든 핵심 메시지가 `합의` 상태
- [ ] 각 slide의 Done when 통과
- [ ] 모든 글자 20pt 이상, 맑은 고딕
- [ ] 담당 표시 shape 모두 삭제, `[ ]` placeholder 남은 것 없음
- [ ] 애니메이션 마지막 상태에서 가려진 것 없음 (PDF로 내보내서 확인)
- [ ] 리허설 5:00 이내 (S02–S10, S11은 띄우고 넘김)
- [ ] `proposal_16.pdf`로 내보내 업로드
