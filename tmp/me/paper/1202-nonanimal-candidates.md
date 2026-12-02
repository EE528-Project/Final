# 동물 소리가 아닌 실제 event data 후보 (page-local 시작 손실 검증용)

작성: 2026-12-02. waveform과 audio는 받지 않았다. 받은 것은 Zenodo/Figshare metadata JSON, zip/rar의 central directory (HTTP range request), label/annotation txt, README/EULA, KNMI QuakeML, EDF header 2개 (각 0.3–0.4 MB 조각)뿐이다. 실수로 DREAMS spindle/K-complex 신호 txt 약 10 MB (압축)를 받았고 바로 지웠다. 네트워크로 받은 양은 약 17 MB다. 남은 파일 위치: `/tmp/claude-1000/-media-hanjeongjin-T7-Workspace-Obsidian-2026Fall-----500----SoC---E3-4--1412-------EE-50078-6-EE-50078-HW-Final/53c38f87-223e-4af1-a246-aa9a0936c6b0/scratchpad/nonanimal/` (임시, 6.6 MB). 분석 script는 같은 scratchpad의 `scripts_na/`에 있다. 모두 `python3 -I`로 돌렸다.

**표기**: [primary]는 dataset page, README, 논문 원문, metadata에서 직접 읽은 사실이다. [counted]는 받은 label이나 listing으로 내가 센 값이다. [estimate]는 근거는 있지만 직접 확인하지 않은 판단이다.

## 결론

- **biopotential (EMG) 1순위는 DREAMS PLM database다.** 밤샘 tibialis EMG 10개 (85 h)에 전문가가 표시한 다리 움직임 4,421개가 있다. 200 Hz에서 r = 0.26, page당 0.15개, 앞 page에도 event가 있는 비율이 0.21이다 [counted]. 손실이 예측된다. 단 독립 피험자는 200 Hz 기준 7명뿐이다 (excerpt 2·4는 50 Hz, 8·9는 같은 녹음) [counted/estimate]
- **EEG 1순위는 vEpiSet (Lin et al. 2025, Figshare, CC BY 4.0)이다.** 환자 84명이 20분씩 연속 녹음됐고, 전문가 3명이 IED를 0.002 s 단위로 표시했다 [primary]. 손실 예측은 IED가 드문 환자 38명에만 적용된다. 이들은 IED page가 6 %, 앞 page에도 IED가 있는 비율이 0.22다 [counted]. spike는 20–200 ms라 r = 0.005–0.05로 이론 범위의 아래 끝이다. 그래서 1순위로 두지만 확신은 PLM보다 낮다
- **acoustic은 TUT Sound Events 2016/2017이 가장 낫지만 예측이 약하다.** 녹음기는 battery로 도는 Roland R-09이고, 3–5분 녹음 64개, 장소 64곳이다. 집 안 impact류는 2 kHz에서 r = 0.67, page당 0.19개지만 앞 page에도 event가 있는 비율이 0.49다 [counted]. 그래서 "드물다" 조건을 반만 만족한다. seismic을 하나 더 넣는다면 KNMI Groningen 시추공 geophone이 있다 (분석가 P pick, 익명 FDSN, 1년에 58개). 다만 Ridgecrest와 같은 class다
- **download 크기 (최소 smoke + 별도 unit의 확인 set)**: PLM 0.21 + 0.25 GB, vEpiSet 0.68 + 4.5 GB, TUT home 0.23 + 0.47 GB이다 [counted, zip/rar member 크기]. Groningen은 event window만 받으면 약 1–3 GB다 [estimate]. 추천 3개 (PLM, vEpiSet, TUT)를 합하면 **약 6.3 GB**다. 모두 zip/rar member 단위 range request로 필요한 unit만 받을 수 있다 (실제로 해 봤다)

## 0. 쓰는 양

- f_w: decimation 뒤 working sampling rate [Hz]
- T_page = 2,048 / f_w: page 하나의 길이 [s]
- d: event 길이 (label의 offset − onset, 또는 duration) [s]
- r = d / T_page: event 길이와 page 길이의 비. 이론상 손실 구간은 r ≈ 0.05–1이다
- n: page당 평균 event 수 = (event 수 × T_page) / (전체 녹음 길이)
- p_prev: event가 시작하는 page 가운데, 바로 앞 page에도 event (같은 target set)가 걸쳐 있는 비율. 작을수록 "앞 page는 대체로 비어 있다"는 조건에 맞는다

## 1. 후보 표 (순위)

| 순위 | dataset (class) | 장치, battery | f_s → f_w, T_page | unit, 길이 | event 수, label | d → r | n | p_prev | smoke / 확인 크기 | 예측 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | DREAMS PLMs (leg EMG burst) | Brainnet 32-ch PSG (병원), battery 아님 [primary] | 200 Hz (2개는 50 Hz) → 200 Hz, 10.24 s | 10 excerpt = 독립 피험자 9명, 그중 200 Hz는 7명. 밤샘 7.7–9.3 h, 합계 84.9 h [counted] | 4,421, 전문가 1명이 onset과 duration 표시 (0.01 s 표기) [primary/counted] | 중앙값 2.68 s (q10 1.08, q90 4.32) → 0.26 [counted] | 0.148 (unit별 0.075–0.34) [counted] | 0.21 (unit별 0.04–0.40) [counted] | 0.21 GB (3명) / 0.25 GB (4명) [counted] | 손실 |
| 2 | vEpiSet (scalp EEG IED) | Nihon Kohden EEG-1200C (병원), battery 아님 [primary] | 500 Hz → 500 Hz, 4.10 s | 84명 (IED 있음 52명), 20분씩 연속, 28 h [primary/counted] | 2,516 IED epoch (4 s). 개별 spike는 MAT 안에 "!" marker로 0.002 s 단위, 전문가 3명 이상 [primary] | spike 20–200 ms → 0.005–0.05, spike-wave 160–660 ms → 0.04–0.16 [primary 길이, r 계산] | IED page 비율: 드문 38명 0.061, 전체 52명 0.159 [counted] | 드문 38명 0.22, 전체 0.55 [counted] | 0.68 GB (5명) / 4.5 GB (33명) [counted] | 드문 38명은 손실, IED가 잦은 14명은 손실 없음 |
| 3 | TUT Sound Events 2016 home (+2016 residential, 2017 street) (생활 소음 event) | Roland Edirol R-09 휴대 녹음기, alkaline 기준 연속 녹음 약 4 h [primary] | 44.1 kHz → 2 kHz, 1.024 s | home 15곳, 3–6분씩, 54 min. 전체 3 scene 64곳 [counted] | home impact류 613 (겹친 것 병합). onset/offset, 1명 annotate (2017은 3명이 presence 검증) [primary/counted] | 중앙값 0.68 s (q10 0.31, q90 2.16) → 0.67 [counted] | 0.193 [counted] | 0.49 (target), 0.75 (아무 event) [counted] | 0.23 GB (home eval 5곳) / 0.47 GB (home dev 10곳) [counted] | 약한 손실 또는 없음 |
| 4 | KNMI Groningen G-network (유발 미소지진, 시추공 geophone) | HGS SM-6 4.5 Hz geophone, 50–200 m 시추공 [primary]. 전원은 확인 못 함 [estimate: 상용 전원] | 200 Hz → 200 Hz, 10.24 s | G* station 296개 (위치 기준), 2015년부터 연속 [counted] | 2022년 event 58개 (M 0–3), 2023 Q1 12개에 P pick 398개, 그중 manual 394개 [counted] | P–coda 약 2–5 s → 0.2–0.5 [estimate] | 약 2 × 10⁻⁵ [counted catalog로 계산] | ≈ 0 [estimate] | event window만: 1년 ≈ 1–3 GB [estimate] | 손실 (Ridgecrest와 같은 class) |
| 5 (참고) | DREAMS Spindles (EEG spindle) | 같은 PSG [primary] | 50–200 Hz → 100 Hz, 20.48 s | 6 excerpt × 30 min = 3 h (expert 2) [counted] | 409, 길이가 대부분 1.00 s로 고정 [counted] | 1.0 s → 0.05 [counted] | 0.78 [counted] | 0.64 [counted] | rar 전체 47 MB [counted] | 손실 없음 (조밀함). 추천하지 않음 |

## 2. 후보별 근거

### 2.1 DREAMS PLM database (1순위, EMG)

- **출처**: Zenodo record 2650142, DOI [10.5281/zenodo.2650142](https://doi.org/10.5281/zenodo.2650142). 파일은 `DatabasePLMs.rar` (562 MB)다 [primary]
- **licence, 익명 확인**: CC BY-NC-ND 3.0 [primary, Zenodo metadata와 rar 안의 `DREAMS_databases_License.txt`]. 연구 목적 사용은 문제없다. 로그인 없이 range request로 rar header를 모두 읽었고, annotation member를 따로 꺼냈다 [counted]. rar main header flag가 0x0000이라 solid가 아니다. 따라서 EDF 하나씩 따로 받을 수 있다 [counted]
- **장치**: "acquired in a sleep laboratory of a belgium hospital using a digital 32-channel polygraph (BrainnetTM System of MEDATEC, Brussels, Belgium)" [primary]. battery 장치가 아니다. 다만 다리 EMG와 다리 움직임은 battery로 도는 wearable (actigraph, 착용형 EMG patch)도 기록하는 신호다 [estimate]
- **녹음**: "10 whole-night PSG recordings coming from patients in which one of the two tibialis EMG was annoted in periodic limb movements by an expert" [primary]. EDF header에 따르면 excerpt1은 모든 channel이 200 Hz, 9.34 h이고, EMG에 HP 10 Hz와 LP 70 Hz가 걸려 있다. excerpt2는 모든 channel이 50 Hz, 7.88 h다 [counted, header 조각]. excerpt4는 파일 크기가 excerpt2와 같아 50 Hz로 본다 [estimate]. 50 Hz에서는 10–70 Hz EMG가 aliasing되므로 두 excerpt는 뺀다
- **독립성**: excerpt8과 excerpt9는 EDF의 압축·비압축 크기가 byte 단위로 같다 (57,688,497 / 276,282,144). 그런데 annotation channel은 EMG2와 EMG3로 다르고, onset이 1 s 안에서 겹치는 event는 496개 중 109개뿐이다 [counted]. 같은 환자의 두 다리로 본다 [estimate]. 그러면 200 Hz 독립 피험자는 1, 3, 5, 6, 7, 8(+9), 10의 7명이다
- **label**: `[vis1_PLMs/EMG3]` 다음 줄마다 `onset duration` (s)이 있다 [counted]. 전문가 1명이다 [primary]. 시각 표기는 0.01 s 단위다 [counted]. 주기성 판정을 통과한 PLM만 표시했는지, 고립된 움직임도 표시했는지는 문서에서 확인하지 못했다 [estimate: PLM만]. 표시되지 않은 고립 움직임은 우리 지표에서 false alarm (candidate 비용)으로만 잡힌다
- **[counted] 통계 (f_w = 200 Hz, T_page = 10.24 s)**: 표 1행과 같다. unit별 n은 0.075–0.34이고, excerpt5만 0.34로 조밀하다. p_prev는 0.04–0.40이다. 사건 간 간격의 unit별 중앙값은 19.6–53.6 s다
- **feasibility (amplitude detector가 recall 0.95에 닿는가)**: database에 포함된 자동 검출 결과 (`Automatic_detection_excerptN.txt`)를 전문가 label과 겹침으로 맞춰 보았다. recall이 0.82이고, 검출 수는 label 수의 1.02배다 [counted]. 그 검출기의 operating point에서 이 값이다. threshold를 낮추면 candidate를 더 내는 대신 0.95에 닿을 여지가 있다 [estimate]. PLM 채점 규칙의 시작 기준은 휴식 EMG보다 8 µV 이상 높아지는 것이다 (AASM 기준, 이 문서에서 원문을 다시 확인하지는 않았다) [estimate]. 그래서 threshold 근처의 약한 event가 많다
- **예측**: 손실. r = 0.26으로 이론 범위 안에 있다. n = 0.15로 page당 1개보다 훨씬 적다. p_prev = 0.21이라 앞 page는 대체로 비어 있다. EMG burst가 threshold 근처이고, 배경 EMG 수준은 수면 단계와 자세에 따라 바뀐다
- **주요 위험**: (1) 독립 unit이 7명이라 unit 수준 검정력이 낮다. (2) label이 PLM 정의 (주기성 조건)에 묶여 있어 "모든 burst"가 target이 아니다. (3) 병원 PSG 장치다
- **크기**: smoke는 excerpt 1, 3, 7로 72.8 + 72.4 + 68.0 = 213 MB다. 확인 set은 excerpt 5, 6, 8, 10으로 64.1 + 53.1 + 57.7 + 73.1 = 248 MB다 (압축 크기) [counted]. 받을 때는 `scripts_na/rar4.py`와 같은 방식 (member offset + range request)을 쓰고, 풀기는 `bsdtar`로 한다 (이 PC의 7z는 RAR 압축 해제를 못 한다)

### 2.2 vEpiSet (2순위, scalp EEG interictal epileptiform discharge)

- **출처**: Lin et al., "An EEG dataset for interictal epileptiform discharge with spatial distribution information", Scientific Data 2025, DOI [10.1038/s41597-025-04572-1](https://doi.org/10.1038/s41597-025-04572-1) (PMC11805897). data는 Figshare DOI [10.6084/m9.figshare.28069568](https://doi.org/10.6084/m9.figshare.28069568), `vepiset-dataset.zip` 16.9 GB 하나다 [primary]
- **licence, 익명 확인**: Figshare metadata의 data licence는 CC BY 4.0이다 (논문 자체는 CC BY-NC-ND 4.0) [primary]. 로그인 없이 zip central directory (3.9 MB, 25,542 항목)를 range request로 받았다 [counted]
- **장치**: "EEG-1200C, Nihon Kohden", 500 Hz, 16 bit, 0.1–70 Hz filter와 50 Hz notch가 걸려 있다. 19개 10–20 전극에 T1, T2, A1, A2, ECG, EMG가 더해진다. "long-term (≥ 2 hours) EEG recording"에서 20분을 잘랐다 [primary]. 병원 장치라 battery가 아니다. 다만 scalp EEG 자체는 battery wearable EEG가 기록하는 신호다 [estimate]
- **녹음과 unit**: 84명 × 20분 연속이고, MAT 파일이 환자당 1개다 (압축 131–146 MB, 평균 136 MB) [counted]. IED가 있는 환자는 52명이다 [primary/counted]. 각성, 수면, 눈 뜸·감음, 일상 활동이 섞여 있다 [primary]
- **label**: 처음에 EEG 전문가가 판독하고, 두 명이 독립 재평가한 뒤, 세 번째 전문가가 불일치를 조정했다. "an annotation temporal resolution of 0.002 seconds"이고, spike/sharp마다 "!"를, 1 Hz를 넘는 연속 방전에는 "! start"/"! end"를 붙였다. label은 MAT 안에 raw data와 함께 저장돼 있다 [primary]. IED 길이는 "typically lasting between 20 to 200 milliseconds"이고, spike-wave는 대부분 160–660 ms다 [primary]
- **[counted] 통계**: zip 안 4 s npy 이름 (`<환자>_<시작 sample>_<끝 sample>_500__<category>`)이 각 환자의 20분을 겹침 없이 빈틈없이 덮는다 (step 2,000 sample) [counted]. f_w = 500 Hz에서 page 1개 (4.096 s)는 epoch 1개와 거의 같다
  - 환자별 IED epoch 비율: 최소 0.006, 사분위 0.034 / 0.081 / 0.229, 최대 0.786
  - 드문 환자 (IED epoch < 20 %) 38명: IED page 비율 0.061, p_prev 0.22. IED가 1 epoch만 이어진 run이 718개, 2 epoch run이 189개, 6 epoch 이상 run이 100개다 (52명 전체 기준)
  - 잦은 환자 14명 (예: DA00103Q 0.79): p_prev가 0.5를 넘는 조밀한 구간이다 → 손실 없음 쪽 대조군
  - f_w = 250 Hz (page = 2 epoch)이면 드문 38명의 IED page 비율이 0.107, p_prev가 0.21이다
  - 주의: epoch label에서 센 값이라 page당 spike 수 (n)는 아직 모른다. IED page 비율이 n의 하한이다. 정확한 n과 d 분포는 MAT를 받은 뒤 "!" marker로 센다
- **예측**: 드문 38명은 손실 쪽이다. 드물고, 앞 page가 대체로 비어 있고, 수면·각성 전환으로 배경이 바뀐다. 다만 spike 단독은 r = 0.005–0.05로 이론 범위 (0.05–1)의 아래 경계에 있다. IED는 배경보다 크지만 sharp wave는 약할 수 있다 [estimate]. IED가 잦은 14명은 조밀한 주기 event라 손실이 없을 것으로 예측된다. 한 dataset 안에서 두 예측을 모두 시험할 수 있다
- **주요 위험**: (1) r이 아래 경계라 손실이 작을 수 있다. (2) 대역 통과 amplitude detector의 IED recall은 확인하지 않았다 (sleep spindle, vertex wave, 근전도 artifact가 경쟁한다). (3) 20분 녹음이라 streaming 기준선의 warm-up이 짧다. 첫 1–2분은 채점에서 빼야 한다 [estimate]
- **크기**: zip member를 하나씩 range request로 받을 수 있다 (local header offset을 listing에 기록해 두었다). smoke는 드문 환자 5명으로 약 0.68 GB, 확인 set은 나머지 드문 환자 33명으로 약 4.5 GB다 [counted, 평균 136 MB × 명수]. MAT 안의 data는 double이라 크다

### 2.3 TUT Sound Events 2016/2017 (3순위, 실제 생활 환경 acoustic event)

- **출처**: Zenodo [10.5281/zenodo.45759](https://doi.org/10.5281/zenodo.45759) (2016 dev), [10.5281/zenodo.996424](https://doi.org/10.5281/zenodo.996424) (2016 eval), [10.5281/zenodo.814831](https://doi.org/10.5281/zenodo.814831) (2017 dev), [10.5281/zenodo.1040179](https://doi.org/10.5281/zenodo.1040179) (2017 eval) [primary]. DCASE 2016 task 3와 2017 task 3의 data다
- **licence, 익명 확인**: TUT EULA다. "use the Licensed Materials for its own internal and noncommercial use and for the purpose of scientific research"이다 [primary, EULA.pdf]. 로그인 없이 meta.zip과 doc.zip을 받았고, audio zip의 central directory도 range request로 읽었다 [counted]
- **장치**: "binaural Soundman OKM II Klassik/studio A3 electret in-ear microphone and a Roland Edirol R-09 wave recorder using 44.1 kHz sampling rate and 24 bit resolution" [primary, README]. R-09는 alkaline 또는 NiMH 전지로 돌고, "Continuous recording: approximately 4 hours" (alkaline)다 [primary, R-09 manual p.16]. battery 장치다
- **녹음과 unit**: 2016 home 15곳 (54.1 min), residential 17곳 (59.0 min), 2017 street 32곳 (120.4 min), 합계 64곳이다. 녹음 하나가 1.7–5.7분이다 [counted, zip 크기 ÷ (44,100 × 2 × 3 B/s)]. 녹음마다 장소가 다르다 ("each in a different location") [primary]
- **label**: onset/offset이 있다. 2016은 연구 보조원 두 명이 나눠 annotate했다. 2017은 1명이 annotate하고 3명이 presence를 검증했으며, 이 과정에서 약 10 %가 빠졌다. 검증은 onset/offset이 아니라 presence만 봤다 [primary]. "annotate all audible sound events"라는 지시가 있었다 [primary]. 시각은 µs 표기지만 실제 정밀도는 사람 귀 기준이다 [estimate: 0.1 s 수준]
- **[counted] 통계 (f_w = 2 kHz, T_page = 1.024 s)**:
  - home impact류 (object impact, snapping, cupboard, drawer, cutlery, dishes, glass jingling)를 합치고 겹친 것은 병합했다: 613개, d 중앙값 0.68 s, r = 0.67, n = 0.193, p_prev = 0.49 (target), 0.75 (아무 event나). unit별 event 수는 4–132개다
  - class별 (같은 class 기준 p_prev): object impact는 250개, r 0.61, n 0.079, p_prev 0.28이다. snapping은 57개, r 0.39, n 0.018, p_prev 0.09다. residential banging은 23개, r 0.38, n 0.007, p_prev 0.09다. street brakes squeaking은 75개, r 1.39, n 0.011, p_prev 0.15지만, 앞 page에 다른 event (차량)가 있는 비율이 0.88이다
  - f_w = 8 kHz (T_page = 0.256 s)이면 대부분 class가 r > 1이 된다. 그래서 2 kHz 근처가 이론 범위에 맞는다
- **예측**: 약한 손실 또는 손실 없음이다. impact는 짧고 (r 0.4–0.7) 많은 수가 작게 들리는 소리다. 하지만 home은 부엌 활동처럼 event가 몰려 나오고 (p_prev 0.49), 물소리·설거지 같은 긴 event가 배경을 계속 바꾼다. "앞 page가 대체로 비어 있다" 조건을 반만 만족한다. snapping과 banging은 조건에 잘 맞지만 수가 각각 57개와 23개로 적다
- **주요 위험**: (1) 녹음이 3–5분으로 짧다. (2) "audible" 기준 label이라 amplitude detector로 recall 0.95가 안 될 수 있다 (배경보다 작은 event가 있다) [estimate]. (3) 2016은 presence 검증이 없다
- **크기**: audio zip member 단위로 받을 수 있다. smoke는 2016 eval home 5곳 0.23 GB, 확인 set은 2016 dev home 10곳 0.47 GB다. residential와 street까지 넣으면 0.24 + 0.55 + 1.27 + 0.39 GB가 더 든다 [counted, 압축 크기]

### 2.4 KNMI Groningen G-network (4순위, seismic, Ridgecrest와 같은 class)

- **출처**: KNMI ODC/RDSA FDSN web service (`rdsa.knmi.nl/fdsnws/{event,station,dataselect}/1`), network NL [primary]. DOI는 따로 확인하지 않았다
- **licence, 익명 확인**: 로그인 없이 event (QuakeML, `includearrivals=true`), station metadata, dataselect 10 s 조각 (G141 HHZ, 3 KB, HTTP 200)을 받았다 [counted]. licence 문구는 확인하지 못했다 [estimate: KNMI open data]
- **장치**: station metadata의 sensor는 "HGS Products SM6H 3C Geophone"이고, 2025-05 이후 일부는 HG-6HS 4.5 Hz다. 깊이는 50 m부터, 200 Hz다 (1,731 channel epoch가 200 Hz, 12개가 100 Hz) [counted]. 시추공 설치라 battery node는 아니다 [estimate]
- **event, label**: Groningen 영역 (위도 52.9–53.6, 경도 6.3–7.3)에서 2022년 event 58개, M은 0–3이다 (0 대 13개, 0.5 대 21개, 1 대 11개, 1.5 이상 13개) [counted]. 2023 Q1에는 event 12개에 P pick 398개가 있고, 그중 394개가 `evaluationMode manual`이다. 120개 station에 pick이 있고 85 %가 G*다 [counted]. S pick은 없다 [counted]
- **예측**: 손실. event가 매우 드물고 (n ≈ 2 × 10⁻⁵), 짧고 (r 0.2–0.5) [estimate], M < 1이 많아 threshold 근처이고, 배경 소음은 낮과 밤의 생활 소음으로 바뀐다. 하지만 Ridgecrest (작은 손실)와 같은 "seismic 국지 event" class라 새 class로 세기 어렵다
- **주요 위험**: event 수가 적고 (1년 58개), 한 event를 수십 station이 함께 보므로 unit 간 독립성이 약하다. 시추공이라 battery node 신호와 거리가 있다
- **크기**: event마다 station별 30분 window (Z만, 약 1.5 B/sample) → pick 1개당 약 0.5 MB, 1년 약 1,900 pick → 약 1 GB다. candidate 수를 세기 위한 배경 2일 × 30 station이 약 1.5 GB다 [estimate]

### 2.5 DREAMS Spindles (참고, 추천하지 않음)

- 6 excerpt × 30 min (expert 2). spindle 409개, 길이는 대부분 1.00 s로 고정이다. 100 Hz에서 n = 0.78, p_prev = 0.64다 [counted]. expert 1은 1,000 s에서 잘렸다 [primary]. 조밀하고 짧아서 이론상 손실이 없을 것으로 예측된다. 합계 3 h이고 라벨 길이가 고정돼 있어 쓰지 않는다

## 3. 확인하고 뺀 것

| dataset | 뺀 이유 |
|---|---|
| EPFL multimodal edge-AI cough (Zenodo 7562332, CC BY 4.0, 0.85 GB) | 착용형 IMU와 마이크라는 점은 좋다. 그러나 zip listing을 보면 녹음이 조건별 조각으로 나뉘어 있고, 조각 길이는 1.7–17.6 s (중앙값 10 s)다 (wav header: 16 kHz, mono, 32 bit) [counted]. 4 h에 기침 4,300개라 조밀하고, 일부러 낸 기침이다 [primary]. 2분 미만 조각이라 제외 기준에 걸린다 |
| footstep floor vibration (Zenodo 5571057, 4691144, 14575148, 18344965) | 실험실 보행이다. 연속 발걸음이라 조밀한 주기 event이고, 이론상 손실 없음 쪽이다 [primary 요약/estimate] |
| Daphnet FoG (UCI) | 착용형 가속도계다. 그러나 freezing은 진폭 증가가 아니라 보행 패턴 변화 (freeze index 비율)라, band-pass amplitude 검출기의 전제에 맞지 않는다 [estimate, 파일은 받지 않았다] |
| AER/AGS North Peace River nodal (2026) | catalog (DIG 2026-0015)만 공개된 것으로 보인다. 연속 waveform이 공개됐는지는 확인하지 못했다 [primary 요약] |
| DREAMS K-complexes | 5 excerpt × 30 min으로 너무 작다 [primary] |

**account나 data-use agreement가 필요하지만 조건에 잘 맞는 것** (별도 기록):
- TUH EEG Events Corpus (TUEV): 연속 임상 EEG에 spike/sharp wave, PLED, GPED, eye movement, artifact를 1 s 단위로 표시했고 환자 수백 명이다. 등록 양식이 필요하다 [estimate, 이번에 확인하지 않음]. IED class로는 vEpiSet보다 크다
- MASS SS2 + MODA spindle 합의 label: MASS는 data-use agreement가 필요하다 [estimate]
- FARSEEING 실제 낙상 가속도 data: 협약이 필요하다 [estimate]

## 4. 재현

- vEpiSet listing: `python3 -I scripts_na/ziplist.py <figshare S3 URL> 16917002806 nonanimal/lin_ziplist.tsv` → `lin_stats.py`, `lin_pages.py <tsv> {1,2}`
- TUT: meta.zip을 받고 audio zip listing을 만든 뒤 → `tut_stats.py nonanimal 2000,8000`, `tut_union.py nonanimal 2000`
- DREAMS: `rar4.py <zenodo URL> list.tsv 'Visual|Automatic|Hypnogram' ann.rar` (주의: 정규식 `\.txt$`는 spindle 신호 txt까지 받는다) → `bsdtar -xf` → `dreams_stats.py plm Visual_scoring1 200`. EDF header는 `rar_partial.py` (member 앞 0.3 MB만 받음)와 `edfhdr.py`로 읽었다
- KNMI: `fdsnws/event/1/query?...&includearrivals=true`와 `format=text`
