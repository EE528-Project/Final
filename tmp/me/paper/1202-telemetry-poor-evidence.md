# Telemetry-poor 지구물리 관측소: 원문 근거 조사 (12/2)

## 결론

1. **이런 배치 class는 실제로 있고 문서로 남아 있다.** 원문에서 확인한 가장 강한 예는 넷이다. (a) MERMAID 해양 지진 float: hydrophone을 연속 기록해 1년 buffer에 두고, Iridium으로는 trigger된 240 s 구간만 보낸다. (b) NOAA DART II 해저 압력계: 15 s raw를 flash에 쓰고, 6시간마다 15분 평균만 acoustic modem과 Iridium으로 보낸다. (c) IRIS PASSCAL 극지 지진 관측소: Iridium SBD로 SOH만 보내고 waveform은 12–14개월 만의 현장 방문 때 회수한다. (d) GLISN 빙상 관측소: Iridium으로는 1 sps만 보내고 전체 data는 정비 방문 때 회수한다.
2. **저장된 구간을 원격으로 요청하거나 검출 parameter를 원격으로 바꾸는 운용도 문서로 있다.** MERMAID는 1년 buffer 구간 요청을 실제로 성공시켰고, filter와 trigger 기준값을 원격으로 바꿨다. DART II에는 "15 s data 1시간 download"와 "검출 threshold 변경 (30–90 mm)" 명령이 있다. GLISN Phase 1은 "limited windows of higher sample rate data"를 회수할 수 있다. BENTO 2 화산 box는 trigger 목록을 보고 raw 구간을 요청한다 (abstract만 확인). 다만 **노드에 저장된 과거 raw에 새 parameter로 검출을 다시 돌린 사례는 찾지 못했다.** 바꾼 parameter는 모두 그 시점 이후 data에만 적용된다.
3. **보고된 link budget과 회수 주기.** 보내는 양은 Iridium SBD 수백 B/day (360 B/day, QUEphone은 월 8 kB), GPS 1 MB/day, Iridium RUDICS 최대 약 20 MB/day (240–260 B/s 지속)이다. 반면 극지 지진 raw는 약 7.8–10 MB/day 생긴다. 회수 주기는 극지 지진 12–14개월 (설계 목표 2년 무정비), UNAVCO 극지 GPS 2년, DART 해저부 4년 이상이다. 초기 해저 압력계는 1년마다 회수했고, MERMAID는 원칙적으로 회수하지 않는다 (수명 5년).
4. **LoRa · LoRaWAN 지진/infrasound 현장 배치에서 raw를 로컬에 두고 요약만 보내는 사례는 full text로 확인하지 못했다.** 실린 것은 Teide · Etna의 온도/환경 LoRa뿐이다. 따라서 "LoRa + 며칠 분 archive" 구성은 근거가 있는 배치가 아니라 우리가 세우는 가정으로 써야 한다.

---

## 0. 방법과 표기

- PDF는 모두 `tmp/me/paper/refs/deploy/`에 두었다 (파일명은 표 참조). 텍스트는 `pdftotext`로만 읽었다
- 쪽 번호: 학술지 논문은 학술지 쪽, 그 밖의 문서는 PDF 쪽이다. 슬라이드는 slide 번호, 포스터는 1쪽이다
- **[primary]**: full text를 직접 읽고 인용한 사실. 포스터 · 학회 슬라이드 (grey literature)도 문서 전체를 읽었으면 [primary]로 적되 "grey"를 덧붙인다
- **[abstract-only]**: 학회 abstract라 abstract가 문서 전체인 경우. 세부 (protocol, 바이트 수)는 확인할 수 없다
- **[secondary]**: 다른 논문이 전한 내용이거나 검색 요약만 본 내용

## 1. 출처 표

| # | 출처 | 분야 | Link (속도·비용) | 보냄 vs 로컬 저장 | 저장량 · 회수 주기 | 원격 구간 요청 / parameter 변경 | PDF | 등급 |
|---|---|---|---|---|---|---|---|---|
| S1 | Simon, Simons & Irving 2021, SRL 92(6) 3657, doi:10.1785/0220210052 | 해양 지진 (float) | Iridium RUDICS (양방향) | 240 s trigger 구간 자동 송신, 나머지는 buffer | 1년 buffer, 수명 5년 | 구간 요청 가능 | `Simon2021_MERMAIDMiscellany_SRL.pdf` (archimer 저자판) | primary |
| S2 | Pipatprathanporn & Simons 2022, GJI 228, 193–212, doi:10.1093/gji/ggab296 | 해양 지진 | Iridium, 약 주 1회 부상 | buffer 속 지진 213개 중 10개만 송신됨 | 1년 buffer, 회수 안 하는 것이 기본 | 양방향, data 요청 | `Pipatprathanporn2022_MERMAID1yrBuffer_GJI.pdf` | primary |
| S3 | Simon, Simons & Irving 2022, GJI 228, 147–170, doi:10.1093/gji/ggab271 | 해양 지진 | Iridium 양방향, 부상 때 명령 file 받음 | trigger 기록만 자동 송신 | 1년 buffer | 1년 전까지 구간 요청 ("done with success"), trigger 기준값 원격 조정 | `Simon2022_MERMAIDSouthPacific_GJI.pdf` | primary |
| S4 | Sukhovich et al. 2015, Nat. Commun. 6:8027, doi:10.1038/ncomms9027 | 해양 지진 (2세대) | Iridium RUDICS | 강한 P파는 즉시 송신, 약한 것은 buffer | buffer 8 Mb (최대 seismogram 128개) | filter와 acceptance parameter를 원격 변경 → 인도양에서 검출 개선 | `Sukhovich2015_MERMAID_NatCommun.pdf` | primary |
| S5 | Princeton EarthScope-Oceans, "The third generation" 웹페이지 | 해양 지진 | Iridium 약 $75/float/월 | wavelet scale 1–4만 송신 | – | 부상마다 명령 file 수신 | HTML (저장 안 함) | primary (web) |
| S6 | Meinig, Stalin, Nakamura & Milburn 2005, "Real-Time Deep-Ocean Tsunami Measuring, Monitoring, and Reporting System: The NOAA DART II Description and Disclosure," NOAA PMEL | 해저 압력 (tsunami) | 해저→buoy는 acoustic 600 baud, buoy→육상은 Iridium 2400 baud | 6시간마다 15분 평균 (Standard Mode), trigger 때 waveform | 15 s raw를 flash에 기록 (약 18 MB/년), 해저부 정비 >4년 | **15 s data 1시간 download, threshold 변경 30–90 mm** | `Meinig2005_DARTII_Description_PMEL.pdf` | primary |
| S7 | Matsumoto et al. 2006, "Autonomous Hydrophones at NOAA/OSU and a New Seafloor Sentry System…", IEEE OCEANS 2006 | 해저 hydroacoustic (T파, 화산) | Iridium 2400 bps | 8 kB 검출 file (event 약 1000개) | 1년에 최대 12회 부상 (월 1회). AUH는 정기 cruise로 정비 | "simple command" 수신 | `Matsumoto2006_QUEphone_AUH_OCEANS.pdf` | primary (QUEphone은 prototype) |
| S8 | Barstow, Beaudoin, Carpenter et al. 2018, EGU2018-2603 | 극지 지진 | Iridium SBD | SOH만 송신 | 현장 media에 기록, 드문 정비 방문 | – | `Barstow2018_PASSCAL_SOH_EGUabs.pdf` | abstract-only |
| S9 | Beaudoin, Parker, Bonnett et al. 2009, EGU 2009 abstract | 극지 지진 | SOH Iridium modem | waveform은 로컬 media | 12–14개월 연속 기록, 2년 무정비 설계, 2 W | – | `Beaudoin2009_PASSCALPolar_EGUabs.pdf` | abstract-only |
| S10 | IRIS PASSCAL Polar Group 2016, "Advances in Remote Seismic Station Technology," Polar Technology Conference | 극지 지진 | RUDICS 약 250 B/s, Iridium Pilot 연 $8,550 | – | raw 생성량 "7.8 Mbyte" (본문 그대로 인용, §2.3) | – | `PASSCAL2016_PTC_RemoteSeismicStationTech.pdf` | primary (grey) |
| S11 | Carpenter et al. (PASSCAL Polar Group), 포스터 "Portable Seismological Instrumentation for Polar Environments" (PDF 2015) | 극지 지진 | XI-202: SBD만 (SOH와 아주 작은 data sample) | SOH | 연중 1.5 W | – | `Carpenter2015_PASSCALPolar_poster.pdf` | primary (grey) |
| S12 | Childs, Reusch & Beaudoin 2014, "Running realtime, year-round seismic stations across the Greenland Ice Sheet," SSA 2014 포스터 | 빙상 지진 (GLISN) | RUDICS 240–260 B/s, 최대 20 MB/day, duty cycle 1–3 h/day | Phase 1은 1 sps와 SOH, 겨울에는 SOH만 | station 쪽 media에서 끌어옴 | **고샘플률 data의 "limited windows" 회수**, 원격 재구성 | `Childs2014_GLISN_RUDICS_SSAposter.pdf` | primary (grey) |
| S13 | Clinton, J. F., et al. 2014, Eos 95(2), 13–14 | 빙상 지진 (GLISN) | Iridium | 가장 외진 곳은 1 sps만 송신 | 전체 data는 정비 방문 때 회수 | – | `Clinton2014_GLISN_Eos.pdf` | primary |
| S14 | GLISN status poster, IUGG 2011 | 빙상 지진 | RUDICS 2.4 kb/s | "SOH and data snippets, and command and control" | – | snippet 요청 | `GLISN2011_StatusPoster_IUGG.pdf` | primary (grey) |
| S15 | White, Johns, Parker, Bonnett & Anderson 2008/2009, PTC (UNAVCO/PASSCAL MRI) | 극지 GPS · 지진 | Iridium modem-to-modem, 1 MB/day는 하루 약 2시간 접속 | GPS daily data | **2년 정비 주기**, 5 W 목표 | "limited system control" | `White2008_…PTC.pdf`, `White2009_…PTC.pdf` | primary (grey) |
| S16 | Bayou 2014/2016, "Powering Science at High Latitudes," PTC (UNAVCO POLENET) | 극지 GPS | Xeos XI-100B/RUDICS, 1 MB/day를 약 1 W 이하로 | SOH, 30 s와 1 Hz GPS | – | – | `Bayou2014_…PTC.pdf`, `Bayou2016_…PTC.pdf` | primary (grey) |
| S17 | Behar 2014, "Recent Polar Instrumentation Developments Using … Iridium SBD," PTC | 빙하 · 화산 장비 | SBD 360 B/day, GPS 약 1 MB/day, 구독료 $30/월 | – | BENTO 수명 1년 | 양방향, update rate 원격 설정 | `Behar2014_IridiumSBD_PTC.pdf` | primary (grey) |
| S18 | Roman, Behar & Elkins-Tanton 2014, "The BENTO Box…," AGU Fall Meeting V33E-03 | 화산 (Telica, Hekla) | Iridium | SOH와 trigger 사건 수 · 진폭만 송신 | – | **trigger 시각 목록을 보고 raw 구간 요청** | `Roman2014_BENTO_AGUabstract.txt` | abstract-only |
| S19 | Meyer et al. 2019, IPSN '19, arXiv:1810.09409 | 암반 붕락 (Matterhorn) | 저전력 무선 (eLWB) | event 요약 packet만 송신 | trigger된 waveform은 SD에 | – | `Meyer2019_EventTriggeredCNN_Matterhorn_arXiv.pdf` | primary (연속 기록은 아님) |
| S20 | Werner-Allen et al. 2006, OSDI (Reventador) | 화산 지진 · infrasound | radio <100 kbps | event report 후 block 요청 | 1 MB flash (약 20분) | base가 block 요청 | `volcano_osdi06.pdf` (기존) | primary (`1202-deployment-evidence.md`) |
| S21 | Lopes Pereira et al. 2014, NHESS 14, 3123 | 화산 WSN | – | – | 임시 배치는 로컬 저장만 | – | `LopesPereira2014_VolcanoWSN_NHESS.pdf` | primary (S20에 대한 내용은 secondary) |

## 2. 출처별 원문 인용

### 2.1 MERMAID (S1–S5): 가장 강한 사례

**Link와 보내는 것**
- "It periodically surfaces at its own discretion to update its location … and to transmit waveforms in near real-time via the commercial Iridium satellite constellation." (S1, archimer PDF p.2) [primary]
- "Our growing database of automatically accumulating 240 s long triggered segments …" (S1, p.2) [primary]
- "Nevertheless, the bulk of the acoustic record never gets transmitted but remains in the instrument's memory, which, in the third [generation] … holds 1 yr of data." (S2, pp.193–194) [primary]
- "In total 213 wave arrivals were matched in this way. Only 10 of those had already been transmitted by MERMAID." (S2, p.194) [primary] → **버퍼에서 사후에 찾은 지진의 약 5 %만 송신되었다**
- "approximately weekly, surfacing" (S2, Fig. 1 caption, p.194) [primary]
- "Under typical settings MERMAID only transmits scales 1 through 4 out of 5 wavelet scales … With these settings IRIDIUM communication costs add up to about $75 per float per month." (S5, 웹페이지) [primary-web]

**원격 구간 요청과 parameter 변경**
- "many similar signals remain retrievable from MERMAID's one-year buffer … and can be recovered upon request using Iridium's two-way RUDICS communication protocol—time, money, bandwidth, and battery-life permitting." (S1, p.3) [primary]
- "MERMAIDs are individually programmable and mission parameters such as parking depth, maximum allowable time interval between GPS fixes, criterion thresholding values to trigger surfacing, and so on, all may be monitored and adjusted thanks to two-way Iridium communication. While the ability exists to request data from the buffer for up to 1 yr prior (which we have done with success), we found the default trigger algorithm to perform well … Indeed the default onboard algorithm was left untouched for the entirety of the deployment" (S3, p.152) [primary]
- "MERMAID surfaces, transmits the new data, downloads mission-command files via satellite, and repeats the process." (S3, p.150) [primary]
- "Though we are unable to reprogram at distance the discrimination algorithm …, two-way communication via Iridium allows us to manipulate digital filters and adapt acceptance parameters in the algorithm (for the satellite communication, we are using the RUDICS service …). This allowed us to improve the detection of seismic signals in the Indian Ocean after first noise samples were obtained" (S4, p.4) [primary] → **배치 전에 정한 parameter가 현장 noise에 맞지 않아 원격으로 다시 맞춘 사례.** 다시 맞춘 parameter는 그 뒤 data에만 적용되었다
- "the buffer, which can contain up to 8 Mb (or at most 128 seismograms), became full … The MERMAID missed all but one of the eight aftershocks" (S4, p.5) [primary] → 2세대는 buffer가 작아 사건을 놓쳤다
- "MERMAID buffers will be open for time-series requests from the broader scientific community." (S1, p.9) [primary]

**회수와 전원**
- "the instruments are not usually recovered, but if and when they are, their memory buffers can be read out" (S2, p.193) [primary]. P0023은 2018-09-13에 배치해 2019-08-15에 우연히 회수했다 (S2, p.194)
- "This latest MERMAID model has a lifetime of five years" (S1, p.2). Lithium battery 사용 (S3, p.150) [primary]

### 2.2 NOAA DART II (S6): 해저 raw 저장 + acoustic/Iridium + 원격 download · threshold 변경

- "The DART II design incorporates two-way communications that enables tsunami data transmission on demand, independent of the automatic algorithm; this capability ensures the measurement and reporting of tsunamis with amplitude below the auto-reporting threshold." (p.1) [primary] → **자동 threshold 아래의 사건을 사람이 요청해 받는 것이 설계 동기다**
- "The early efforts used internal recording systems that were deployed and recovered at one -year intervals" (p.4) [primary]
- Table 1: "Maintenance interval, buoy: Greater than 2 years / Maintenance interval, tsunameter: Greater than 4 years / Sampling interval, internal record: 15 seconds / … Tsunami data report trigger: Automatically by tsunami detection algorithm; On-demand, by warning center request" (p.6) [primary]
- "the computer reads the pressure and temperature data and stores the data in a flash memory card. A 15-second sampling period generates about 18 megabytes of data per year." (p.7) [primary]
- "These batteries are designed to last for four years on the seafloor; however, this is based on assumptions about the number of events that may occur and the volume of data request from the shore." (pp.7–8) [primary] → 원격 요청의 양이 전원 예산에 들어간다
- "Standard Mode reports once every six hours. Information reported includes the average water column height, battery voltages, status indicator, and a time stamp." (p.8) [primary]
- 원격 명령 목록: "Download one hour of high frequency data (15-second data) … Change tsunami detection threshold (30 to 90 mm range)" (p.10) [primary]
- "acoustic modems … operate in the 9-14kHz frequency band at 600 baud" (p.10). "Data is transferred at 2400 baud" (Iridium, p.9) [primary]. 전원은 alkaline D-cell pack (pp.7, 9) [primary]

### 2.3 극지 지진 · GPS (S8–S17)

**PASSCAL (지진)**
- "Portable seismic experiments typically do not have the infrastructure or resources to telemeter data in real time. Stations are designed to be standalone and record data to onsite media. Infrequent service trips, their frequency dependent on sample rate, storage size and budgetary constraints, are scheduled to assess station health and collect data. … for high-latitude deployed stations, an Iridium based short burst data modem that provides SOH information to users to aid in service trip planning." (S8) [abstract-only]
- "Our design is premised on a 2W autonomous system recording to local media capable of lasting two years without service. … a state‐of‐health (SOH) Iridium modem … A station designed to record continuously for 12‐14 months is deployed with approximately 2000Ah of battery capacity … Continued development on Iridium communications for partial or complete data transmission is ongoing" (S9) [abstract-only]
- "XI-202 … SBD only (SOH and very small data samples)"; "we can currently operate year-round seismic stations on as little as a 1.5 Watt average power draw." (S11, 포스터) [primary-grey]
- "Up to 15KB/sec transmission …, compared with ~250 Bytes/sec running to RUDICS on current hardware (XI-100)" (S10, slide 7). "Estimated annual costs based on average Antarctic data production of 7.8Mbyte/mo. at 40 and 1Hz 3ch seismic data + SOH (~237Mbyte/mo). … Cost/year 1 unit: $8550" (S10, slide 10) [primary-grey]. 주의: 원문 단위가 서로 맞지 않는다. 7.8 MB × 30 ≈ 237 MB이므로 7.8 MB는 **하루** 생성량으로 읽힌다
- "Low power Iridium-based satellite telemetry for state-of-health, control and data recovery"; "Data recovery rates for continuous, year-round recording exceeds 90%" (PASSCAL Polar brochure) [primary-grey]

**GLISN (그린란드 빙상 지진)**
- "In the most remote regions, data sampled at 1 sps are retrieved using Iridium satellite modems, with the complete data set retrieved during maintenance visits. Elsewhere, the full data stream is transmitted in near-real time." (S13, pp.13–14) [primary]
- "The current sustainable average bandwidth observed is 240-260 bytes/s. This is sufficient to move a peak of 20 MB/day. However, as our existing data loads per station are ~9-10 MB/day …" (S12) [primary-grey]
- Phase 1: "Pulling data stored on station-side media … Automated collection (3 sessions/day) of all continuous SOH and 1 sps seismic waveform data … Combined XI-100B modem transmission time of 1-3 hrs per day" (S12) [primary-grey]
- 운용 mode: "1. SOH only in Winter power-savings mode, NO time series data 2. SOH only, NO time series data 3. Duty-cycled RUDICS, 1 sps and SOH …" (S12) [primary-grey]
- "**Phase 1 provides near realtime 1 sps data with the option to retrieve limited windows of higher sample rate data** … RUDICS provides the option to remotely adjust short or long-term changes in data collection strategy by reconfiguring the station-side hardware" (S12) [primary-grey]
- "An SBD message is sent to the XI-100B with a "RUDICS-On" timer value. After the timer expires, the modem shuts down …" (S12) [primary-grey]
- "Xeos Iridium RUDICs system for real time telemetry: Currently used for SOH and data snippets, and command and control." (S14) [primary-grey]

**UNAVCO/POLENET (GPS)**
- 설계 목표: "Minimize power draw. Nominal 5W continuous load … 1 MB daily data retrieval … 2 year service interval" (S15 2009, slide 2) [primary-grey]
- "1 MB is ~2 hrs connect/day, but remote modem ON 12 hours/day (bad comms link or data catchup)"; "Modems cycled on/off to save power." (S15 2009, slide 5) [primary-grey]
- "Year-round comms for data retrieval and limited system control" (S15 2008, slide 2) [primary-grey]
- "Less then 1W for 1Mb data download per day"; "SBD Messaging, RUDICS, State of health" (S16 2014, slide 16) [primary-grey]

**Behar (Iridium SBD 규모 감 잡기용, 지진 장비는 아님)**
- "Data per day: 360 bytes (Depth Reading, Temp, Atmos Pressure, System Voltage) … Connection Method: Iridium Modem, 9601 SBD Transceiver" (S17, slide 9) [primary-grey]
- "Records position every 30 sec, 35kb/hour … ~1mbyte/day" (GPS를 Iridium으로, S17, slide 10). "Cost: Unit ~3K, Subscription $30/month"; "Two way comms. for setting any update rate" (slide 8) [primary-grey]

### 2.4 화산 (S18, S20, S21)

- BENTO 2: "motivated by a need to avoid having to telemeter raw seismic data, which at 20-100 Hz/channel is far too voluminous for cost- and power-effective transmission through satellite networks such as Iridium. Our solution is to regularly transmit only state-of-health information and descriptions of the seismic data (e.g., 'triggered' seismic event rates and amplitudes), rather than the data itself. … Currently, it is possible to request specific time segments of raw seismic data from a BENTO 2 through the Iridium network, based on regularly transmitted lists of automated trigger times, allowing verification of any apparent changes in seismic event rate. BENTO 2 prototypes have recently been deployed at Telica Volcano, Nicaragua; and Hekla Volcano, Iceland." (S18) [abstract-only]. BENTO 1에 대해서는 "The measurement interval and other sensor parameters … can be adjusted directly or remotely (through the Iridium network)" (S18) [abstract-only]. 정식 논문은 찾지 못했다
- Reventador (S20): radio <100 kbps라 연속 송신 불가, flash 연속 저장, base의 block 요청, 배치 전에 정한 EWMA parameter 때문에 검출률 약 1–5 %. 원문 인용은 `1202-deployment-evidence.md`에 있다 [primary]
- "Complex networking solutions may discourage outside connectivity from being set up for temporary deployments, with data only being stored locally using hard drives or flash devices." (S21, p.3123) [primary]. S20에 대해 "the limited resources of each node only allowed the recording of 20 min worth of data, and only transmitted one event at a time … resulted in the loss of data recordings of a giant explosion" (S21, p.3124) [S20 내용으로는 secondary]

### 2.5 산사태 · 암반 (S19)

- "Wireless sensor networks have been introduced to cover a larger area while removing the requirement of data retrieval … They either provide the option for remote data download or transmit short, event-triggered segments." (p.2) [primary]
- "transmitting the raw sensor data of each detected event in realtime for many sensor is infeasible due to bandwidth and energy limitations" (p.4) [primary]
- "samples the geophone signal at 1 ksps and stores data in SD card storage until the signal remains below the trigger threshold values … (event timestamp, positive/negative threshold trigger counts, event duration, peak amplitude, position of peak amplitude) are assembled into a data packet that is queued for transmission over the wireless network … while the full waveform data is available for further processing" (p.5) [primary]
- 배치: "Matterhorn Hörnligrat at 3500 m a.s.l. since 08/2018" (p.1) [primary]. 단, 연속 raw가 아니라 **trigger된 구간만** SD에 저장한다

### 2.6 해저 hydrophone (S7)

- "While recording the sound, it also runs an interrupt-driven detection routine so that when an acoustic event meets certain criteria, it records the time and the event's signal to a "detection file" in flash memory. … transmits its position and the detection file to shore. It also accepts a simple command from the shore" (p.2) [primary]
- "the QUEphone can monitor up to a year with up to 12 dives, allowing updates once a month." (p.2) [primary]
- "Although the data speed is only 2400 bps … A typical 8 kilobyte detection file is large enough to hold time and magnitude information for approximately 1000 events" (p.3) [primary]
- 기존 AUH 계류 hydrophone: "2.7 terabytes … collected"; "it is not real-time and requires routine cruises for servicing." (p.1) [primary]

## 3. 질문별 답

### (1) 이 배치 class는 실제로 있고 문서로 남아 있는가?

있다. 정의의 세 요소 (raw를 로컬에 연속 기록, link가 raw를 나르기에 부족, 작은 data만 보내다가 나중에 물리적으로 회수)를 모두 **full text로** 만족하는 예는 다음과 같다.

| 예 | 로컬 raw | link 부족의 근거 | 보내는 것 | 회수 |
|---|---|---|---|---|
| MERMAID (S1–S4) | hydrophone 연속, 1년 buffer | Iridium 비용 · 전원 ("time, money, bandwidth, and battery-life permitting") | 240 s trigger 구간 (buffer 지진의 약 5 %) | 원칙상 회수 안 함 |
| DART II (S6) | 15 s 압력, flash (18 MB/년) | acoustic 600 baud → Iridium 2400 baud, 전원 4년 | 6시간마다 15분 평균과 상태 | 해저부 4년 이상 |
| PASSCAL 극지 (S8–S11) | 40 Hz · 1 Hz 3성분, 로컬 media | Iridium RUDICS 약 250 B/s, Pilot 연 $8.5k | SOH만 (SBD) | 12–14개월, 설계 2년 |
| GLISN 빙상 (S12–S13) | 100 sps 연중 기록 | RUDICS 240–260 B/s, duty cycle 1–3 h/day | 1 sps와 SOH (겨울에는 SOH만) | 정비 방문 때 전체 회수 |

BENTO 2 화산 box (S18)는 이 class에 꼭 맞지만 abstract만 있다.

### (2) 저장 구간을 원격으로 요청하거나 새 parameter로 다시 trigger하는 운용이 문서로 있는가?

- **구간 요청: 있다.** MERMAID (1년 buffer, 요청 성공: S3 p.152), DART II ("Download one hour of high frequency data": S6 p.10), GLISN Phase 1 ("limited windows of higher sample rate data": S12), BENTO 2 (trigger 목록을 보고 raw 구간 요청: S18, abstract-only), Reventador (radio로 block 요청: S20)
- **원격 parameter 변경: 있다.** MERMAID (filter와 acceptance parameter: S4 p.4, trigger 기준값: S3 p.152), DART II (threshold 30–90 mm: S6 p.10), BENTO 1 (측정 간격 · sensor parameter: S18)
- **저장된 과거 raw에 새 parameter로 노드에서 검출을 다시 돌린 사례: 찾지 못했다.** 모든 사례에서 바꾼 parameter는 그 이후 data에 적용된다. 과거 구간이 필요하면 **raw를 통째로 요청**한다 (MERMAID, DART, GLISN, BENTO). MERMAID 문서는 그 비용을 "time, money, bandwidth, and battery-life permitting"이라고 적고, DART 문서는 "volume of data request from the shore"를 battery 수명 가정에 넣는다
- 운용상의 동기도 원문에 있다. DART II는 자동 threshold 아래의 tsunami를 받기 위해 on-demand를 넣었다 (S6 p.1). MERMAID는 첫 noise sample을 본 뒤 parameter를 고쳐 검출을 개선했다 (S4 p.4). 반대로 S3에서는 기본 trigger가 잘 동작해 바꾸지 않았다 (p.152). 따라서 "parameter 재조정이 항상 필요하다"고 쓰면 과장이다

### (3) 보고된 link budget과 회수 주기

| 항목 | 값 | 출처 |
|---|---|---|
| Iridium SBD 상태 · 환경 data | 360 B/day | S17 slide 9 |
| 해저 검출 file | 8 kB/월 (event 약 1000개), 평균 약 270 B/day (계산) | S7 p.2–3 |
| DART II 평상시 | 6시간마다 1 report (15분 평균), report당 약 30 s | S6 p.8–9 |
| 극지 GPS | 1 MB/day 목표, 하루 약 2시간 접속 | S15 slide 2, 5 |
| Iridium RUDICS 지속 대역 | 240–260 B/s → 최대 20 MB/day | S12 |
| 극지 지진 raw 생성량 | 약 7.8 MB/day (40+1 Hz 3성분+SOH), GLISN 9–10 MB/day | S10 slide 10, S12 |
| 비용 | MERMAID 약 $75/float/월. Iridium Pilot 연 $8,550. SBD 구독 $30/월 | S5, S10, S17 |
| 회수 · 정비 주기 | PASSCAL 극지 12–14개월 (설계 2년), UNAVCO GPS 2년, DART buoy 2년 이상 · 해저부 4년 이상, 초기 해저 압력계 1년, QUEphone 1년 (월 1회 부상), MERMAID 회수 안 함 (수명 5년) | S9, S15, S6, S7, S1 |

정리하면, 지진 raw (약 8–10 MB/day)는 Iridium RUDICS가 duty cycle 없이 계속 켜져 있어야 겨우 실린다. 전력 · 비용 때문에 그렇게 못 하는 곳에서는 **SOH만 (수백 B/day)** 보내거나 **1 sps · 요약 · trigger 구간**만 보낸다. 회수 주기는 **1–2년**이 일반적이다.

## 4. 빈칸 · 주의

- **LoRa/LoRaWAN**: 지진 · infrasound 노드를 화산 · 빙하 · 산사태에 배치해 raw를 로컬에 두고 요약만 보낸 사례를 full text로 찾지 못했다. 검색에서는 Teide (토양 온도)와 Etna (IoT 환경)만 나왔고 둘 다 지진이 아니며, full text도 읽지 않았다. Svalbard 빙하 LoRa는 AGU abstract로 수압 · 온도 센서다 [secondary]. 원고에서 LoRa는 "가정한 link"로 쓰고, 실재하는 배치의 근거로는 Iridium 사례를 대야 한다
- **Swarm/Argos/Iridium Certus를 쓰는 지진 관측소**: 찾지 못했다
- **Ross Ice Shelf (RIS/DRIS)**: "data volume too large to transmit across the Iridium satellite link"라는 Antarctic Sun 기사를 검색 결과로만 봤다 (사이트 접속 실패) [secondary]
- **GLISN의 "limited windows"**: 포스터 문장이라 요청 크기 · 빈도는 알 수 없다
- **BENTO 2**: abstract뿐이다. trigger 목록의 형식, 요청 크기, 배치 기간은 확인할 수 없다
- 접속 실패로 못 받은 것: Southampton Glacsweb geophone 논문 (eprints 봇 차단), Seismica SG-box 논문 (봇 차단), Nootka buoy (TLS 오류), WHOI acoustic buoy (404), PASSCAL polar 장비 페이지 (TLS 오류)
- 내려받은 양: 약 110 MB (PDF 21개, `refs/deploy/`)
