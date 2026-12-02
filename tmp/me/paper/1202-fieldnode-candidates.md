# 원격 field node가 기록한 실제 event data 후보 (geophysical / structural / environmental 한 domain)

작성: 2026-12-02. 받은 것: USGS ComCat catalog (CSV)와 event별 phase-data QuakeML (picks), INGV catalog와 QuakeML 1개, EarthScope station metadata, waveform 조각 (event 72개 × 100 s, 1시간 파일 4개), Zenodo metadata. 모두 합쳐 약 23 MB이고, 그중 waveform은 약 2.6 MB다. 위치: `/tmp/claude-1000/-media-hanjeongjin-T7-Workspace-Obsidian-2026Fall-----500----SoC---E3-4--1412-------EE-50078-6-EE-50078-HW-Final/53c38f87-223e-4af1-a246-aa9a0936c6b0/scratchpad/fieldnode/` (임시). 분석 script는 같은 scratchpad의 `scripts/`에 있다 (`parse_picks.py`, `evdur.py`, `page_stats.py`, `noisevar.py`). 받은 파일은 모두 `python3 -I`로 regex 파서와 repo의 `host/realdata/mseed.py` 복사본으로만 읽었다.

**표기**: [primary]는 service 응답, metadata, 공식 page에서 직접 읽은 사실이다. [counted]는 받은 catalog, pick, waveform으로 내가 센 값이다. [estimate]는 근거는 있지만 직접 확인하지 않은 판단이다.

## 결론

- **1순위는 AVO Iliamna 화산 (network AV)이다.** 60일에 AVO 분석가가 처리한 VT 지진 329개가 있고, 그중 92 %가 M < 0이다 (중앙값 M −0.65). manual P pick의 불확실성은 중앙값 0.03 s다. 50 Hz에서 r = 0.24–0.44, station당 page당 0.005개, p_prev 0.14–0.15이고, 배경 소음은 시각에 따라 4–12배 바뀐다 [counted]. 손실 예측 조건 4개를 모두 만족한다. station은 태양광과 battery로 돈다 [primary]. smoke는 0.11 GB, 다른 화산 (Katmai 또는 Spurr)에서 하는 확인 set은 0.23 GB다 [estimate]
- **2순위는 PNSN Mount St. Helens (UW/CC/PB)다.** pick의 99 %가 manual이고, 불확실성은 중앙값 0.06 s, r = 0.63 (100 Hz), p_prev 0.02로 가장 드물다. 하지만 station당 event가 하루 1개뿐이라 60일을 받아야 한다 (3 station에 2.0 GB) [counted/estimate]. 손실이 예측되며, 주된 위험은 통계 power다
- **HVO Kīlauea와 INGV Etna는 3, 4순위다.** 둘 다 공개 catalog에 남은 event가 M ≥ 1 근처로 크다. Kīlauea는 100 Hz에서 r ≈ 1.5–2로 이론 범위를 벗어난다. Etna는 pick 불확실성이 0.2–0.6 s로 거칠다. 둘 다 손실이 약하거나 없을 것으로 본다
- **structural (bridge/SHM) 쪽은 쓸 만한 것을 찾지 못했다.** KW51 철도교 (Zenodo, 45.6 GB)는 연속 기록이 아니다. "two train passages and six periods of ambient vibration per day"로 잘라 둔 data라서, event 앞에 빈 page가 이어지는 조건을 만들 수 없다 [primary]. 화산 infrasound도 IVE BDF (50 Hz) channel은 있지만, 공개 분석가 explosion pick 목록은 찾지 못했다
- 모든 후보가 Ridgecrest, KNMI와 같은 "국지 지진" class다. 새로 더하는 점은 장치 (산 위에서 태양광과 battery로 도는 원격 node)와 조건 (M < 0 event와 바람, 빙하에 따라 바뀌는 배경)이다

## 0. 쓰는 양

- f_w: decimation 뒤 working sampling rate [Hz]. 화산 지진의 대역 (2–15 Hz)을 고려해 native rate를 쓴다. AV 50 Hz, UW/CC/HV 100 Hz
- T_page = 2,048 / f_w: page 하나의 길이 [s]. 50 Hz면 40.96 s, 100 Hz면 20.48 s
- d: event 길이 [s]. waveform 조각에서 쟀다. 2–15 Hz band-pass, 0.5 s RMS envelope을 만들고, 잡음 수준은 P 앞 25 s envelope의 중앙값으로 잡는다. d는 P부터 envelope이 2 × 잡음 수준 아래로 내려가 2 s 이상 머무는 시점까지의 시간이다 (최대 60 s)
- r = d / T_page: event 길이와 page 길이의 비. 이론상 손실 구간은 r ≈ 0.05–1이다
- n: page당 평균 event 수 = (event 수 × T_page) / (전체 기간)
- p_prev: event가 시작하는 page 가운데, 바로 앞 page에도 [onset, onset + d] 구간이 걸친 event가 있는 비율
- peak SNR: event 시작 15 s 안의 envelope 최댓값 ÷ 잡음 수준 (진폭비)
- 배경 변동: event 앞 25 s 잡음 RMS의 q90/q10 (event마다 시각이 다름). 1시간 파일에서는 1분 RMS의 q90/q10

## 1. 후보 표 (순위)

| 순위 | dataset | 장치, 전원 | f_s → f_w, T_page | unit, 기간 | event 수, pick | pick 정밀도 | d → r | n (page당) | p_prev | M 분포 | smoke / 확인 크기 | 예측 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | AVO Iliamna VT (AV network, ComCat `av` + phase-data) | BHZ broadband 6개와 SHZ 1개, 산 위 hut, "marine batteries, and solar panels" [primary] | 50 Hz → 50 Hz, 40.96 s [primary] | Iliamna station 7개 (ILCB, ILLG, ILNE, ILS, ILSW, ILW, IVE) [primary]. 60일 연속 | `av` 329개 / 60일. 1주 샘플: av event의 P pick 290개 중 287개 manual. station당 manual P 77–85개 / 7일 [counted] | manual P 중앙값 0.03 s, q90 0.03 s [counted] | ILS 중앙값 10 s, ILW 18 s (범위 3–42 s) → 0.24–0.44 [counted] | station 기준 5.2–5.8 × 10⁻³, catalog 기준 2.6 × 10⁻³ [counted] | station 0.14–0.15, catalog 0.02 [counted] | M < 0: 302, 0–1: 24, 1–2: 3 (중앙값 −0.65) [counted] | 3 st × 7일 ≈ 0.11 GB / Katmai 또는 Spurr 3 st × 14일 ≈ 0.23 GB [estimate, 실측 226 KB/h] | **손실** |
| 2 | PNSN Mount St. Helens (UW, CC, PB, ComCat `uw` + phase-data) | HHZ broadband (CC, UW), EHZ borehole (PB). crater station은 "run on power provided by the exterior solar panels" [primary, USGS] | 100 Hz → 100 Hz, 20.48 s (50 Hz면 40.96 s) [primary] | 반경 0.15° 안 HHZ/EHZ station 약 20개 [counted]. 60일 | 1년 462개, 60일 71개. P pick 1,030개 중 1,010개 manual [counted] | manual P 중앙값 0.06 s, q90 0.15 s [counted] | HOA 13 s, SHW 14 s (범위 4–44 s) → 0.63–0.68 (50 Hz면 0.32) [counted] | 2.2–2.5 × 10⁻⁴ [counted] | 0.02–0.03 [counted] | 1년: M < 0: 128, 0–1: 298, 1–2: 33, ≥ 2: 3 [counted] | 3 st × 30일 ≈ 1.0 GB / 별도 기간이나 station으로 60일 ≈ 2.0 GB [estimate, 실측 457 KB/h] | **손실** (event 수가 적어 power가 약함) |
| 3 | HVO Kīlauea (HV, ComCat `hv` + phase-data) | HHZ broadband. "powered by small solar panels and a battery" [primary, USGS] | 100 Hz → 100 Hz, 20.48 s | Kīlauea 주변 HHZ/EHZ 약 30개 [counted]. 30일 | 30일 72개 (reviewed 48, automatic 24). P pick 2,112개 중 1,548개 manual [counted] | manual P 중앙값 0.03 s, q90 0.15 s [counted] | KOSM 40 s, SBL 30 s → 1.5–2.0 (50 Hz면 0.73–0.98) [counted] | 3.6–3.7 × 10⁻⁴ [counted] | 0.04 [counted] | M < 1: 1, 1–2: 59, ≥ 2: 12 (중앙값 1.79) [counted] | 3 st × 30일 ≈ 0.95 GB / 0.95 GB [estimate, 실측 436 KB/h] | 100 Hz는 손실 없음, 50 Hz는 경계 |
| 4 | INGV Etna (IV, INGV fdsnws event `includearrivals=true`) | HH* broadband [primary]. 전원은 확인 못 함 | 100 Hz → 100 Hz, 20.48 s [estimate] | 반경 0.25° 안. 1년 | 1년 478개. 확인한 1개 event에 pick 10개, 그중 6개에 `manual` 표기 [counted] | uncertainty 0.2–0.6 s [counted, 1 event] | 15 s로 가정 → 0.73 [estimate] | 3.1 × 10⁻⁴ [counted, catalog] | 0.03 [counted] | M < 1: 9, 1–2: 384, ≥ 2: 85 (최소 0.7) [counted] | event 주변 window만 받아 ≈ 0.3 GB [estimate] | 약한 손실 |
| 비교 | KNMI Groningen (이전 문서 `1202-nonanimal-candidates.md`) | 시추공 geophone, 상용 전원으로 추정 | 200 Hz, 10.24 s | — | 2022년 58개, pick 대부분 manual | — | 0.2–0.5 [estimate] | 약 2 × 10⁻⁵ | ≈ 0 | M 0–3 | 1–3 GB | 손실 |

배경 변동 (event 앞 잡음 RMS의 q90/q10) [counted]:
- Iliamna: ILS 4.4, ILW 12.3. 1시간 안에서도 ILS의 1분 RMS q90/q10이 4.2다
- MSH: HOA 1.6, SHW 7.2
- Kīlauea: KOSM 2.2, SBL 2.8. 1시간 안의 KOSM은 1.2다

peak SNR 중앙값 (최솟값) [counted]:
- Iliamna: ILS 15 (3.6), ILW 22 (6.2)
- MSH: HOA 13 (4.2), SHW 15 (3.8). PNSN이 QuakeML에 기록한 station별 amplitude SNR은 중앙값 22, q10 9.9다
- Kīlauea: KOSM 57 (2.9), SBL 28 (1.8)

## 2. 후보별 근거

### 2.1 AVO Iliamna (1순위)

- **접근**: catalog는 `https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&latitude=60.03&longitude=-153.09&maxradiuskm=20&starttime=...`로 받는다. pick은 event마다 `...query?eventid=<id>&format=geojson`을 받고, 거기 있는 `phase-data` product의 `quakeml.xml`에 들어 있다. waveform은 `https://service.earthscope.org/fdsnws/dataselect/1/query?net=AV&sta=ILS&cha=BHZ&...`로 받는다 (`service.iris.edu`는 이 주소로 redirect된다). 모두 로그인 없이 HTTP 200으로 받았다. 받은 것은 catalog 581행, phase-data 166개 (7.0 MB), waveform 24개 조각과 1시간 파일 1개다 [counted]
- **licence**: network DOI 10.7914/SN/AV [primary, StationXML]. dataselect가 익명으로 열린다 [counted]. ComCat은 USGS data라 public domain이다 [estimate, USGS 정책]
- **장치, 전원**: AVO 설명에 따르면 "AVO's seismic stations are typically equipped with a hut to shelter the electronics, marine batteries, and solar panels to power the instruments"다 ([avo.alaska.edu/about/seismology](https://avo.alaska.edu/about/seismology)) [primary, 검색 snippet으로 확인]. 같은 template을 쓰는 AVERT 문서는 hut 하나에 12 V 100 Ah AGM battery 24–30개, 평균 약 8 W, 해가 없어도 약 3개월 버틴다고 적었다 ([AVERT power-system](https://data.avert.ldeo.columbia.edu/data-types/power-system/background)) [primary, 검색 snippet]. 우리 논문이 말하는 "battery로 도는 원격 sensor node"와 정확히 같다
- **channel**: ILCB, ILLG, ILNE, ILS, ILSW, IVE는 BHZ 50 Hz이고, ILW는 SHZ 50 Hz다. IVE에는 infrasound channel BDF 50 Hz도 있다 [primary, station service]
- **event와 pick**:
  - 60일 (2026-10-01 – 11-30) 동안 반경 20 km 안에 581개가 있다. 그중 AVO (`av`)가 위치를 정한 VT 지진이 329개로 모두 reviewed다. 나머지는 AEC (`ak`)가 정한 것으로, 깊이 30 km 이상의 slab 지진과, 11/8–15 한 주에 몰린 "other event" 91개다 [counted]
  - "other event" 91개는 ak의 automatic pick이 많고 (P pick 540개 automatic, 160개 manual) 종류가 분명하지 않다. 빙하나 지표 event일 수 있다 [estimate]. 그래서 `av` 지진만 truth로 쓴다
  - av event의 P pick은 287개 manual, 3개 automatic이다 [counted]
- **page 통계**: 50 Hz에서 T_page = 40.96 s다. station 기준 (ILS, ILW의 manual P, 7일): n = 5.2–5.8 × 10⁻³, event page 비율 0.6–0.8 %, p_prev 0.14–0.15다. 연이은 event 간격이 T_page보다 짧은 비율은 0.13–0.14다 [counted]. catalog 기준 (av, 60일)은 n = 2.6 × 10⁻³, p_prev 0.02다 [counted]
- **예측**: **손실**. r 0.24–0.44, 드묾, 대부분 M < 0, peak SNR 최소 3.6, 시각에 따라 바뀌는 배경 (바람, 빙하)으로 네 조건을 모두 만족한다
- **확인 set**: 같은 network의 다른 화산을 쓴다. 60일 동안 Katmai group은 av 284개 (M < 0이 153개, n = 2.2 × 10⁻³, p_prev 0.03), Spurr는 113개 (M < 0이 83개, n = 8.9 × 10⁻⁴, p_prev 0.02)다 [counted, catalog]. station과 기간이 겹치지 않는다
- **위험**:
  - Ridgecrest와 같은 국지 지진 class다
  - 50 Hz라 15 Hz 위 성분은 없다. 그래도 화산 VT의 주 대역 (2–15 Hz)은 들어간다
  - catalog에 없는 더 작은 event가 detector에 걸린다. 이것은 recall에는 영향이 없고 false alarm 계산에만 영향이 있다
  - p_prev가 station 기준 0.14로, catalog 기준 (0.02)보다 높다. 1주 샘플이 작아서일 수 있다. smoke에서 다시 센다

### 2.2 PNSN Mount St. Helens (2순위)

- **접근**: ComCat `uw` catalog와 phase-data, EarthScope dataselect (CC.HOA.HHZ, UW.SHW.HHZ, PB.B202.EHZ)로 받는다. 모두 익명 HTTP 200이었다 [counted]. network DOI는 10.7914/SN/UW와 10.7914/SN/CC다 [primary]
- **장치, 전원**:
  - USGS 사진 설명은 crater station에 대해 "batteries and other hardware allows the station to run on power provided by the exterior solar panels"라고 적었다 ([USGS](https://www.usgs.gov/media/images/monitoring-station-maintenance-crater-mount-st-helens)) [primary, 검색 snippet]
  - iMUSH 임시 station은 "65-pound car battery ... 1-2 large solar panels"이다 ([imush.pnsn.org](https://imush.pnsn.org/news/articles/2014/06/20/seismic-installation-ramping-up.html)) [primary, 검색 snippet]
  - PB borehole station의 전원은 확인하지 못했다
- **event와 pick**:
  - 반경 15 km 안에 60일 71개, 1년 462개가 있고 모두 reviewed다 [counted]
  - P pick 1,030개 중 1,010개 manual, S pick은 552개다. manual P 불확실성은 중앙값 0.06 s, q90 0.15 s다. station별 ML amplitude와 SNR도 함께 있다 [counted]
- **page 통계**: 100 Hz에서 r = 0.63–0.68, n = 2.2–2.5 × 10⁻⁴, p_prev 0.02–0.03이다. 1년 catalog 기준은 n = 3.0 × 10⁻⁴, p_prev 0.01이다 [counted]
- **예측**: **손실**. 매우 드물고, r이 범위 안에 있다
- **위험**: station당 하루 약 1개라, 30일이어도 station당 약 30개다. recall 차이 몇 %를 가리려면 60일 × 3 station 이상 (약 2 GB)이 필요하다 [estimate]. HOA의 배경 변동은 1.6으로 작다

### 2.3 HVO Kīlauea (3순위)

- **접근**: ComCat `hv`, EarthScope dataselect (HV.KOSM.HHZ, HV.SBL.HHZ)로 받는다. 익명 HTTP 200이었다 [counted]. DOI는 10.7914/SN/HV다 [primary]
- **전원**: "Most of our stations are powered by small solar panels and a battery to store power for continued operation at night and during rainy periods" ([USGS Volcano Watch](https://usgs.gov/news/volcano-watch-hvo-maintains-wide-seismic-network-big-island)) [primary, 검색 snippet]
- **event**: 30일 72개 가운데 24개는 automatic만 있다. 공개 catalog의 사실상 하한은 M ≈ 1이다 (M < 1은 1개) [counted]
- **예측**: 100 Hz에서는 r ≈ 1.5–2라 손실이 없다. 50 Hz로 낮추면 r ≈ 0.73–0.98이라 경계다. event가 커서 (peak SNR 중앙값 28–57) "약하다" 조건도 약하다

### 2.4 INGV Etna (4순위)

- **접근**: `https://webservices.ingv.it/fdsnws/event/1/query?eventId=<id>&includearrivals=true`가 익명 HTTP 200으로 pick을 준다. dataselect (IV.EMFO.HHZ 60 s, 8.7 KB)도 익명으로 열렸다 [counted]. licence는 확인하지 못했다 [estimate: INGV open data]
- **event**: 1년 478개이고 M ≥ 0.7 (중앙값 1.5)이다. 확인한 event 하나는 pick이 10개였고 그중 vertical 성분은 4개, uncertainty 0.2–0.6 s였다 [counted]
- **예측**: 약한 손실. 정밀도가 거칠고 event가 비교적 크다

### 2.5 제외한 것

- **KW51 철도교** (Zenodo 3745914, CC BY-NC-SA 4.0, 45.6 GB): "Data is provided for two train passages and six periods of ambient vibration per day" [primary]. event가 미리 잘려 있어 연속 stream의 page 조건을 재현할 수 없다. 열차는 진폭도 커서 "약하다" 조건에 맞지 않는다
- **화산 infrasound**: AV.IVE.BDF (50 Hz)를 익명으로 받을 수 있다 (1시간 429 KB) [counted]. 하지만 station별 onset이 붙은 공개 explosion catalog는 찾지 못했다

## 3. 받을 양 정리

- 실측 크기 [counted]: AV BHZ 50 Hz는 226 KB/h (약 5.4 MB/일), CC HHZ 100 Hz는 457 KB/h (11 MB/일), HV HHZ 100 Hz는 436 KB/h (10.5 MB/일)
- Iliamna smoke (ILS, ILW, ILNE × 7일, manual P 약 230 station-event): 0.11 GB. 확인 set (Katmai 또는 Spurr 3 station × 14일): 0.23 GB [estimate]
- MSH smoke (HOA, SHW, B202 × 30일, 약 90 station-event): 1.0 GB. 확인 set (별도 60일): 2.0 GB [estimate]

## 4. 재현 방법

- catalog: `fdsnws/event/1/query?format=csv&latitude=..&longitude=..&maxradiuskm=..&starttime=..&endtime=..&minmagnitude=-3`
- pick: event마다 geojson의 `properties.products["phase-data"][0].contents["quakeml.xml"].url`을 받는다. P는 `<phaseHint>`, HV는 `<arrival><phase>`에 있다. `evaluationMode`와 `time/uncertainty`도 읽는다
- 이번에 쓴 기간: Iliamna pick은 2026-11-08 – 11-15, MSH는 2026-10-01 – 11-30, Kīlauea는 2026-10-31 – 11-30
