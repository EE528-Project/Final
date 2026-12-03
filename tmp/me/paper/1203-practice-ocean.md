# 1203 Field-practice survey: telemetry-poor ocean nodes (OBS, MERMAID, hydrophones, acoustic buoys/gliders, DART)

작성 2026-12-03. 사실만 기록하고 method 주장은 하지 않는다. 범위는 ocean node (OBS, MERMAID float, autonomous hydrophone, DMON/LFDCS buoy·glider, DART tsunameter, moored passive acoustic recorder)이다. EEG/ECG와 medical use는 제외했다.

읽는 법:
- 인용은 PDF를 `pdftotext -layout`로 뽑은 text에서 그대로 옮겼다. 쪽 번호는 **PDF page** (pN)이다. 학술지 쪽 번호가 다르면 괄호 안에 함께 적었다.
- 어떤 질문에 대한 답이 문서에 없으면 "not stated"로 적었다.
- 문서 text에 없는 내용 (web 검색 결과, vendor page, 내가 계산한 값)은 **UNVERIFIED** 또는 "(계산값)"으로 표시했다.
- 내려받은 파일은 모두 untrusted data로 다뤘다. `pdftotext`로 읽기만 했고 실행한 것은 없다.

Q1 link로 무엇을 보내는가 · Q2 누가, 어떤 latency와 completeness로 쓰는가 · Q3 기록된 손실 · Q4 배치 후 command / data request · Q5 binding constraint · Q6 저자가 직접 밝힌 open problem

Sources: 기존 PDF 8개 (deploy/, systems/)와 새 PDF 12개 (`tmp/me/paper/refs/practice/ocean/<ShortName>/`)를 썼다. 새 PDF 크기는 모두 합쳐 약 42 MB이다.

---

## A. 기존 PDF

### A1. Pipatprathanporn & Simons 2022 — MERMAID P0023 1-yr buffer
- File: `tmp/me/paper/refs/deploy/Pipatprathanporn2022_MERMAID1yrBuffer_GJI.pdf`
- Cite: S. Pipatprathanporn, F. J. Simons, "One year of sound recorded by a MERMAID float in the Pacific", GJI 228:193–212 (2022). doi:10.1093/gji/ggab296
- **Q1** "Reporting seismograms in near-real time, within hours or days after they were recorded" (p1). MERMAID 자체 보고분은 "ten 200–250 s long acoustic data segments" (p5)였다. "At the time of data transmission, Global Positioning System (GPS) location and time are obtained and bundled as metadata." (p3). Bytes/day와 link 비용은 not stated.
- **Q2** Mantle tomography 용이다 (p1). 수치로 된 latency 요구는 not stated.
- **Q3** "In total 213 wave arrivals were matched in this way. Only 10 of those had already been transmitted by MERMAID." (p2). "Nevertheless, the bulk of the acoustic record never gets transmitted but remains in the instrument's memory" (p1). "For 8 of these, the triggering caused the recording to be halted and the ascent to be initiated, resulting in truncated records." (p5). 다른 event는 "did not trigger automatic reporting by MERMAID P0023 nor by any other MERMAID instrument" (p8). 이 수치들은 "fortuitous recovery" (p2) 뒤에야 알 수 있었다.
- **Q4** "MERMAID's current satellite protocol provides for two-way communication that allows for data requests (Simon et al. 2021b)." (p2). 이 논문에서는 request를 쓰지 않았고 buffer를 회수해서 읽었다.
- **Q5** Energy: "returns to the surface ... on average every 6–7 d. At this rate of data return, the lifetime of a MERMAID instrument on a single set of lithium batteries is about 5 yr." (p3). 왕복 surfacing은 "about 22 hr round-trip ... during which recording is halted" (p3)이다.
- **Q6** "A new model MERMAID instrument, which will de-emphasize teleseismic earthquake detection and instead report time-varying noise spectral densities directly, has been designed" (p10, conclusions). "61 arrivals from candidate earthquakes ... remain as yet unidentified" (p8).

### A2. Simon, Simons & Irving 2021 — "A MERMAID Miscellany"
- File: `tmp/me/paper/refs/deploy/Simon2021_MERMAIDMiscellany_SRL.pdf` (Archimer author version)
- Cite: J. D. Simon, F. J. Simons, J. C. E. Irving, SRL 92(6):3657–3667 (2021). doi:10.1785/0220210052
- **Q1** "transmits acoustic pressure records from global earthquakes within hours or days of their rupture" (p1). 기본 보고 단위는 "the 240 s segment that is transmitted automatically" (p4)이다.
- **Q2** 정량값은 not stated. 사용자로는 "the broader scientific community" (p9)를 들었다.
- **Q3** "There are likely many more similar phases that were recorded but not (yet) reported by MERMAID." (p9). "None of the signals discusses here were requested from the buffer." (p8). 1500 m parking depth와 onboard algorithm은 T wave를 일부러 피한다: "MERMAID's current onboard detection algorithm ... rather explicitly rejects T waves" (p5).
- **Q4** "can be recovered upon request using Iridium's two-way RUDICS communication protocol—time, money, bandwidth, and battery-life permitting." (p3). "Requesting data segments of interest from floats currently operational remains an option for a period of one year. Beyond such requests ... adjustments to the detection algorithm may be made" (p9). "MERMAID buffers will be open for time-series requests from the broader scientific community ... scientific requests are welcome by email to the first author." (p9). 이 논문에는 request 횟수와 결과가 not stated.
- **Q5** 같은 p3 인용에 time, money, bandwidth, battery-life가 모두 제약으로 나온다.
- **Q6** "Studying S-wave detection thresholds will require systematically reporting longer data segments, or requesting them from MERMAID's one-year buffer." (p4).

### A3. Simon et al. 2022 — MERMAID South Pacific (SPPIM, 16 floats)
- File: `tmp/me/paper/refs/deploy/Simon2022_MERMAIDSouthPacific_GJI.pdf`
- Cite: J. D. Simon et al., GJI 228:147–170 (2022). doi:10.1093/gji/ggab271
- **Q1** "Candidate signals that do not trigger immediate surfacing are stored in memory and marked for transmission at the next opportunity. ... MERMAID transmitted five of the possible six wavelet and scaling coefficient sets ... seismoacoustic pressure time-series sampled at 20 Hz." (p4).
- **Q2** "immediate surfacing and data transmission within hours of recording the strongest signals" (p6). 사용 목적은 tomography이고 latency 요구는 not stated.
- **Q3** "So many M 5–5.9 events went undetected that ... the mean miss rate (around 4 events per day) is reported" (p11). "of all M 7 earthquakes that occurred globally while the complete Princeton array was deployed, three remained unreported" (p11). OBS와 비교하면 "around 10 high-quality ... teleseismic residuals retained per MERMAID per year compared with around 35 for BBOBS and PLUME. ... we were instead presented with data segments preselected for us by the onboard detection algorithm." (p18).
- **Q4** "parking depth, maximum allowable time interval between GPS fixes, criterion thresholding values to trigger surfacing, and so on, all may be monitored and adjusted thanks to two-way Iridium communication. While the ability exists to request data from the buffer for up to 1 yr prior (which we have done with success), we found the default trigger algorithm to perform well ... the default onboard algorithm was left untouched for the entirety of the deployment for all 16 floats" (p6). Buffer request가 성공했다는 진술은 있지만 횟수와 양은 not stated.
- **Q5** "about 5 yr (∼250 dive cycles) on a single lithium battery charge" (p3).
- **Q6** "we are confident that we would bolster the MERMAID catalogue with appropriate data requests from its buffer." (p18). "∼15 additional uncatalogued earthquakes ... detected by every MERMAID ... the analysis of those records is the target of future work" (p11).

### A4. Sukhovich et al. 2015 — MERMAID first operational results
- File: `tmp/me/paper/refs/deploy/Sukhovich2015_MERMAID_NatCommun.pdf`
- Cite: A. Sukhovich et al., Nat. Commun. 6:8027 (2015). doi:10.1038/ncomms9027
- **Q1** "If this is identified as a strong P wave, the MERMAID ascends for transmission of the recorded waveform as well as its global positioning system (GPS) coordinates ... P waves of smaller amplitudes and/or with a less certain identification are stored in a buffer for later transmission" (p2). "sampled at 40 Hz, but transmitted (after wavelet compression) at either 20 or 5 Hz ... giving 200-s long seismograms" (p4).
- **Q2** Latency: "transmitting seismograms in quasi-real time" (p2). 수치로 된 요구는 not stated.
- **Q3** Success rate (M≥6.5): Mediterranean 51 %, Indian Ocean 35 %, Pacific 63 % (p2–p3). 지진 swarm에서는 "because of buffer overflow the MERMAID missed all but one of these stronger events). Only the limitations in the memory buffer size prevented detecting many more small-magnitude earthquakes" (p3).
- **Q4** Yes, 결과도 적혀 있다: "Signal transmission by Iridium satellite is two way and allows for modification of filtering and detection parameters, as well as of the operating depth" (p2). "Though we are unable to reprogram at distance the discrimination algorithm ..., two-way communication via Iridium allows us to manipulate digital filters and adapt acceptance parameters ... This allowed us to improve the detection of seismic signals in the Indian Ocean after first noise samples were obtained." (p4). "the high-pass corner frequency of this filter was raised from 0.1 to 1.0 Hz. This resulted in fewer false triggers" (p4). "This significantly increased the number of detected P waves." (p3).
- **Q5** Storage (buffer overflow, p3)와 energy: "carry enough battery load to function for about 2 years" (p2). Link는 "RUDICS service that allows the transmission of large amounts of data at a reasonable cost" (p4).
- **Q6** 더 긴 수명의 다음 세대 float (p2)를 들었다. 그 밖의 open problem은 not stated.

### A5. Meinig et al. 2005 — DART II description
- File: `tmp/me/paper/refs/deploy/Meinig2005_DARTII_Description_PMEL.pdf`
- Cite: C. Meinig, S. E. Stalin, A. I. Nakamura, "Technology Developments in Real-Time Tsunami Measuring, Monitoring and Forecasting" / DART II description, NOAA PMEL (2005)
- **Q1** Standard Mode: "reports once every six hours. Information reported includes the average water column height, battery voltages, status indicator, and a time stamp" (p8). 메시지에는 "Four values for water column height ... corresponding to 15-minute intervals" (p11)가 들어 있다. Event Mode: "Waveform data are transmitted immediately (less than a three-minute delay)" (p8). Link는 acoustic modem "600 baud" (p10)과 Iridium "2400 baud ... A typical Standard Mode report takes approximately 30 seconds" (p9)이다. 저장은 "A 15-second sampling period generates about 18 megabytes of data per year." (p7).
- **Q2** Tsunami Warning Center가 쓴다. "Reporting delay: Less than 3 minutes", "Maximum status report interval: Less than 6 hours", "Reliability and data return ratio: Greater than 80%" (p6). "The cumulative data return ratio for the array from 1997 – 2003 exceeded 91%." (p3).
- **Q3** "the November 17, 2003 2 cm tsunami observed at a DART buoy (less than the 3 cm self-trip threshold) resulted in a surprisingly large 40 cm wave recorded on the north shore of Oahu ... clearly demonstrated the need for bi-directional communications" (p3).
- **Q4** Yes, 설계에 들어 있다: "The warning center issues commands that are queued in a server until the DART II buoy is in Listen Mode." 명령 목록에는 "Download one hour of high frequency data (15-second data)", "Trip tsunameter into Event Mode", "Change tsunami detection threshold (30 to 90 mm range)", "Get engineering data from tsunameter"이 있다 (p10). 운용 횟수는 not stated.
- **Q5** Energy: "designed to last for four years on the seafloor; however, this is based on assumptions about the number of events that may occur and the volume of data request from the shore. Battery monitoring is required" (p7–p8).
- **Q6** Not stated. 문서는 description 성격이다.

### A6. Matsumoto et al. 2006 — NOAA/OSU autonomous hydrophones and QUEphone
- File: `tmp/me/paper/refs/deploy/Matsumoto2006_QUEphone_AUH_OCEANS.pdf`
- Cite: H. Matsumoto et al., OCEANS 2006 MTS/IEEE
- **Q1** "it surfaces to transmit its position at the surface and a small data file to shore via satellite" (p1). "A typical 8 kilobyte detection file is large enough to hold time and magnitude information for approximately 1000 events: 4-byte time ..., 1-byte duration ..., 2-byte event magnitude, and 1-byte space. This would take less than 1 minute to transmit" (p3). Link는 Iridium "2400 bps" (p3)이다.
- **Q2** "opportunities are missed for observing seafloor eruptions or whale migration as they occur" (p1). Moored AUH에 대해서는 "it is not real-time and requires routine cruises for servicing" (p1). 수치 latency 요구는 not stated. 갱신 주기는 "up to 12 dives, allowing updates once a month" (p2)이다.
- **Q3** Onboard detector를 AUH archive data에 시험한 결과다: "Of the 24 true T-wave events, 18 were correctly detected ... 6 true events were missed. ... 38 acoustic events in total, of which 20 were false detections, for a false alarm rate of 52%." (p4). AUH archive 규모는 "2.7 terabytes" (p1)이다.
- **Q4** "It also accepts a simple command from the shore at the end of the satellite connection" (p2). 운용 사례는 not stated (2006년 당시 prototype).
- **Q5** Energy: "With the current battery capacity (100 AHr), ... up to a year with up to 12 dives" (p2).
- **Q6** "The algorithm obviously is not perfect and requires refinement." (p4).

### A7. Baumgartner et al. 2019 — moored DMON/LFDCS buoy (Massachusetts)
- File: `tmp/me/paper/refs/systems/Baumgartner2019_Buoy_MEE.pdf`
- Cite: M. F. Baumgartner et al., "Persistent near real-time passive acoustic monitoring for baleen whales from a moored buoy", Methods Ecol. Evol. (2019)
- **Q1** "regularly relays summary detection data, detailed detection data, status information (e.g. system voltage, available memory)". Summary는 "tallies of classified calls ... every 15 min"이고 detail은 "pitch tracks ... only up to a maximum of 8 kilobytes of detection data per hour" (p3). "transmit these data to shore every 2 hr via the Iridium satellite system" (p2). Audio는 "archived to flash memory on a 50% duty cycle (30 min every hour). These recordings were accessible upon recovery" (p3).
- **Q2** 사용자: "researchers, managers, the United States Coast Guard and other stakeholders via email and text messages" (p2), Whale Alert app, USCG One View (p4). "near real‐time occurrence estimates were displayed on the website within minutes of the analyst's review" (p4). Analyst는 "once a day" (p2) 검토한다. Coast Guard는 "postponing training exercises when whales were present" (p13).
- **Q3** "generated 7,379,987 pitch tracks ..., of which 1,464,471 (20%) were delivered ... (owing to the 8‐kilobyte limit" (p7). Missed detection은 "27% to 67% during 15‐min tally periods and 12%–42% over daily time scales" (p7). Right whale의 경우 "the most common reason (67% of missed detections) was because upcalls occurred after the 8‐kilobyte per hour limit was reached" (p7). 이 수치들은 mooring 회수 뒤 archive audio와 비교해서 얻었다.
- **Q4** Not stated (rate는 "configurable"이라고만 적혀 있다, p3).
- **Q5** Link cost: "This data transmission limitation is designed solely to reduce operating costs by limiting (a) the amount of data sent through the Iridium satellite service and (b) time spent by the analyst" (p3). Analyst 비용은 "about 30–45 min per day per platform" (p10)이다.
- **Q6** "There may be some benefit to sending more pitch track data than allowed by the 8‐kilobyte limit ...; however, the additional costs of data transmission and analyst time must be weighed" (p12).

### A8. Baumgartner et al. 2020 — Slocum glider DMON/LFDCS
- File: `tmp/me/paper/refs/systems/Baumgartner2020_Glider_FMARS.pdf`
- Cite: M. F. Baumgartner et al., Front. Mar. Sci. 7:100 (2020)
- **Q1** "the amount of pitch track data sent each hour was limited to 8 kilobytes (kB) to constrain the cost of sending the data and the time and cost of reviewing those data ... during Iridium satellite communication sessions once every 2 h." (p3).
- **Q2** "The United States government will soon use right whale passive acoustic detections to trigger dynamic management areas designed to reroute or slow ships" (p11). Detection은 "to direct aerial and shipboard surveys to whale locations" (p11)에도 쓰인다. 수치 latency는 위 2 h 주기 말고는 not stated.
- **Q3** 2015년 mission: "2,095,986 pitch tracks were generated ... of which 412,980 (19.7%) were transmitted"; 2016년: "356,267 (16.2%)" (p6). "Missed detection rates ranged from 34–64% on 15-min time scales and 17–24% on daily time scales" (p7). 원인으로는 "low calling rates, data limitation (i.e. the 8 kB h−1 limit on transmitted pitch tracks), low amplitude calls, and interfering sounds" (p8)를 들었다.
- **Q4** Glider piloting은 있다 (author contributions, p11). Detection 설정을 바꾸거나 data를 request했다는 기록은 not stated.
- **Q5** Link cost와 analyst cost (p3).
- **Q6** Over 50 missions (p11). 그 밖에는 위 Q3의 원인 목록이다.

---

## B. 새로 내려받은 PDF (`tmp/me/paper/refs/practice/ocean/`)

### B1. Kohler et al. 2020 — seafloor GSN plan + community survey
- File: `practice/ocean/Kohler2020_SeafloorGSNPlan_SRL/Kohler2020_SeafloorGSNPlan_SRL.pdf` (Caltech accepted version), `.../Kohler2020_supplement.pdf`
- Cite: M. D. Kohler et al., SRL 91(3):1343–1355 (2020). doi:10.1785/0220190123
- **Q1** 제안 내용이다: "continuous telemetry of low-rate (1 Hz) seismic data from the seafloor to shore. Two-way communications between shore and seafloor station should allow users to get selected segments of high-rate data." (p6). Nootka 사례: "continuous low-rate (1 Hz) seismic and oceanographic data were telemetered acoustically from the seafloor to a moored buoy, and from there to shore via an Iridium satellite link. Shorter, user-specified segments of high-rate seismic data were also telemetered" (p8).
- **Q2** Survey (55명) 결과: latency에 대해 "less than a few seconds" 8.93 %, "tens of seconds to days" 21.43 %, "several weeks to months, or longer are OK" 69.64 % (supplement p7). 본문은 "Nearly 70% indicated that latencies of weeks to months are acceptable." (p7)와 "Short latency is of urgent importance to seismologists and agencies charged with hazard mitigation" (p7)이라고 쓴다. "societal concerns require near-real-time observations (minutes to a few days) from the seafloor" (p5).
- **Q3** Not stated.
- **Q4** 요구 사항으로 나온다. "A critical feature is the ability to update software." (p5). Wave Glider 쪽은 "higher sample rates are possible upon demand" (p7).
- **Q5** Energy와 link: "With sufficient power to download full bandwidth data (50 Hz), operations can occur for at least 20 days." (p8). Wave Glider는 "Much of the time lag occurred while linking to a satellite"였고 "average latency ... about 4.3 min" (p8). "Satisfying such a demand would weigh heavily on seafloor station design and cost." (p7).
- **Q6** "Routine optical data retrieval from a seafloor sensor package requires innovative ideas" (p8). 장기 battery 교체도 open problem으로 남아 있다 (p5).

### B2. Berger, Laske, Orcutt & Babcock 2016 — Wave Glider telemetered OBS (EGU abstract)
- File: `practice/ocean/Berger2016_EGUabs/Berger2016_EGUabs.pdf`
- Cite: J. Berger et al., Geophys. Res. Abstr. 18, EGU2016-4994 (2016). 본 논문 (Earth Space Sci. 3:68–77, doi:10.1002/2015EA000137)은 Wiley가 자동 download를 막아서 받지 못했다.
- **Q1** "Acoustic communications connect the OBP instruments with OSG while communications between the gateway and land are provided by the Iridium satellite constellation." (p1). 계획은 "telemetering 1 sps data streams continuously plus an average of 1 hour /day of 40 sps data-on-demand" (p1)이다.
- **Q2** 수치 요구는 not stated. 달성치: "the median total data latency was 260 s and the data loss less that 0.2% when the wave glider was within 1.5 km of the central point" (p1).
- **Q3** 위의 <0.2 %가 기록된 손실이다. 1.5 km 밖에서의 손실은 not stated.
- **Q4** 설계에 "data-on-demand"가 들어 있다 (p1). 실제 사용 횟수는 not stated.
- **Q5** "The longevity of the bottom package will be limited by its energy supply but at least two years is feasible" and "Biofouling is likely to be the limiting factor on the length of operation of a single OSG" (p1).
- **Q6** "The next generation will incorporate a towable OBP and a keel mounted rather than towed acoustic modem" (p1).
- 주의: 도착 시간이 abstract에는 "161 hours"로, Kohler 2020 (p7)에는 "261 hr"로 적혀 있다. 원 논문으로 확인하지 못했다 (UNVERIFIED).

### B3. Stähler et al. 2016 — RHUM-RUM OBS network performance (non-telemetered baseline)
- File: `practice/ocean/Stahler2016_RHUMRUM_AdvGeo/Stahler2016_RHUMRUM_AdvGeo.pdf`
- Cite: S. C. Stähler et al., Adv. Geosci. 41:43–63 (2016). doi:10.5194/adgeo-41-43-2016
- **Q1** Telemetry가 없다. 13개월 동안 57대 OBS를 배치했고 data는 회수한 뒤에만 얻었다.
- **Q2** Not stated (data는 "publicly available at the end of 2017", p1).
- **Q3** "of the 57 stations, 46 and 53 yielded good seismometer and hydrophone recordings ... 94 and 80 % of the theoretically possible yields." (p1). "Three out of 48 DEPAS stations ... delivered neither seismometer nor hydrophone data because their data loggers failed (reason unclear)." 아홉 station에서는 "The levelling mechanisms failed ... Automatic, prolonged attempts to level the sensors drained their batteries prematurely so that the functioning hydrophones also ran out of power 8–9 months into the experiment." (p7, 학술지 p49). "a significant number of DEPAS clocks stopped before recovery, so that the skew could not be measured" (p8, 학술지 p50). 이 손실들은 모두 회수 뒤에 발견됐다. 회수 작업은 "Recovery took five weeks" (p5)였다.
- **Q4** 불가능하다 (link 없음).
- **Q5** Energy: "single battery tube only accommodated batteries for 8–9 months" (p5).
- **Q6** Levelling failure의 "reasons that are still under investigation" (p7).

### B4. Nolet et al. 2019 — MERMAID Galápagos (first-generation fleet)
- File: `practice/ocean/Nolet2019_MERMAIDGalapagos_SciRep/Nolet2019_MERMAIDGalapagos_SciRep.pdf`
- Cite: G. Nolet et al., Sci. Rep. 9:1326 (2019). doi:10.1038/s41598-018-36835-w
- **Q1** Table 1 (p2)에 float별 "data sent (kB)"가 있다. 예: MERMAID 24는 25개월 동안 196번 surfacing하며 4474 kB를 보냈다. 하루 약 6 kB이다 (계산값). "the data for this paper were transmitted at 20 sps" (p2).
- **Q2** Tomography 용이다. "The ability to view the data in quasi-real time" (p7). 수치 요구는 not stated.
- **Q3** "A total of 1329 signals were transmitted, of which 719 could be identified with an earthquake ... The remaining transmissions include many false triggers" (p2). "In one rare instance a PP wave triggered data transfer, indicating that we may have missed information by tuning the trigger algorithm to higher frequency P waves and/or by restricting data transfer to the first arrival only" (p4). "one of the MERMAIDs that lived only six months. The cause of its sudden disappearance is not known." (p4).
- **Q4** 1세대 float에는 없었고 교훈으로 적었다: "more data can be retrieved if – besides the automatic transmission following a trigger – data can be requested on command from a buffer. These improvements have since been implemented in a new MERMAID design" (p4).
- **Q5** Energy: "lifetime ... 21 months on average, was limited by the finite battery capacity, and thus determined by ... the number of surfacings and the duration of data transmission" (p2). Link cost: "the cost of sending data per Iridium satellites, using Rudics protocol, was about $ 100 per float per month ... Transmission costs also depend on the appetite of the user" (p7). Recovery: "one day's ship time is usually more expensive than the cost of the instrument itself" (p7).
- **Q6** 위 Q3/Q4의 trigger 범위와 수명 문제이다.

### B5. González et al. 2005 — NTHMP tsunameter network
- File: `practice/ocean/Gonzalez2005_NTHMPTsunameter_NatHaz/Gonzalez2005_NTHMPTsunameter_NatHaz.pdf`
- Cite: F. I. González et al., Nat. Hazards 35:25–39 (2005)
- **Q1** "Automatic hourly reports provide 'tide mode' data with a 15-minute sampling interval ... 'Event mode' provides data with a 15- to 60-second sampling interval" (p7).
- **Q2** Tsunami Warning Center가 쓴다. Design goals (Table I, p5): "Reporting delay <2 min", "Maximum status report interval <6 hours", "Reliability and data return >80%", "On-demand, by warning center request". "The warning centers must receive and evaluate all tsunami observations, whether or not their amplitudes exceed 3 cm at a particular station." (p7).
- **Q3** Table II (p6): 2003년 1–8월 station 46404의 data return은 3.0–99.9 %였고 평균 42.0 %, network 평균은 89.6 %였다. "Currently, event mode data cannot be acquired by the Tsunami Warning Centers unless an on-board tsunami detection algorithm triggers data transmission. ... a station may record an amplitude of less than 3 cm at the low-amplitude fringe of the main energy beam for a tsunami that is, in fact, large and destructive." (p7).
- **Q4** "In June 2003, a prototype bi-directional tsunameter was deployed ... and has been reliably tripped into a high data rate mode from a desktop." (p7–p8). 다음 세대는 "two-way communication via Iridium ... for on-demand data delivery" (p8)이다.
- **Q5** Ship cost: "By far, the largest expense ... is ship time, which currently costs about $22K per day ... about $250K for a new system and $30K per year for maintenance" (p8).
- **Q6** "the network needs to be expanded to at least 25–50 tsunameter stations" (p7). "establishment of systems to acquire Iridium data at Tsunami Warning Centers will be required" (p8).

### B6. Eblé, Stalin & Burger 2001 — DART data acquisition and QA
- File: `practice/ocean/Eble2001_DARTQA_ITS/Eble2001_DARTQA_ITS.pdf`
- Cite: M. C. Eblé et al., ITS 2001 Proceedings, Session 5-9, pp. 625–632
- **Q1** "the BPR sends a four-sample data message to the surface buoy on an hourly schedule ... Individual 15-s averaged data values are stored internally by the BPR for post-recovery downloading and processing." (p3). Link는 GOES DCS이다. Event mode는 "transmitted on the random channel (132) for a minimum of 3 hours" (p3).
- **Q2** "for immediate dissemination to NOAA's Tsunami Warning Centers" (p2). 수치는 not stated.
- **Q3** "If a transmission is abandoned the time series will contain a temporal data gap." (p5). "Messages that are lost or received incomplete by the PMEL DRGS are retrieved from the Wallops Island DAPS ... every 30 min." (p7). 이것은 ground 쪽 재수신이다.
- **Q4** DART I에는 없었다 (one-way GOES).
- **Q5** "routine evaluation of system power measurements" (p1). 그 밖에는 not stated.
- **Q6** "Future plans include increasing the network from six to ten buoys." (p1).

### B7. Angove et al. 2019 — ocean observations required for tsunami forecasts
- File: `practice/ocean/Angove2019_TsunamiObsReq_FMARS/Angove2019_TsunamiObsReq_FMARS.pdf`
- Cite: M. Angove et al., Front. Mar. Sci. 6:350 (2019)
- **Q1** DART 4G "feature a higher sampling rate (1 Hz) ... then apply a low-pass filter to the total signal, filtering seismic noise" (p12).
- **Q2** Warning center와 emergency manager가 쓴다. "warning centers need to be able to issue a 'best estimate' forecast within 5–10 min of an earthquake ... warning centers cannot provide this level of certainty within 10 min" (p5).
- **Q3** "The other important limitation is the current latency of the reception of tsunameter data. ... most operational systems do not have the rapid detection capabilities of the DART 4G system ... particularly problematic in the near field." (p17).
- **Q4** Not stated.
- **Q5** Cost: "these systems and systems like them are expensive and in some locations may provide more limited coverage than their predecessors" (p18). Cabled system은 "The disadvantage is the high capital cost" (p12)이다.
- **Q6** "Today, we have neither all the required data sets nor the means to globally implement these tools." (p18).

### B8. Van Parijs et al. 2009 — archival vs real-time passive acoustic sensors
- File: `practice/ocean/VanParijs2009_RealtimePAM_MEPS/VanParijs2009_RealtimePAM_MEPS.pdf`
- Cite: S. M. Van Parijs et al., Mar. Ecol. Prog. Ser. 395:21–36 (2009). doi:10.3354/meps08123
- **Q1** Cornell auto-buoy: "Short sound clips of North Atlantic right whale up-call detections, with accompanying buoy information data such as buoy ID, location and voltage, are sent through GPS to an iridium satellite and via radio signal using ... CDMA" (p10, Fig. 6 caption).
- **Q2** Management 용도: "The latter often require action to be taken in as close to real-time as possible for protection measures to be effective. ... marine mammals can alter their distributions and movements daily" (p9). Detection은 "forwarded to the SAS and other parties for management and mitigation" (p10)된다. 수치 latency는 not stated.
- **Q3** 시각 감시의 기준선: "it is estimated that only 33% of all whales are detected on a given day" (p10). Military 시스템은 "data access and recording bandwidth are usually severely restricted" (p8). Archival ARU에 대해서는 "the data collected by ARUs can easily run into multiple terabytes in size" (p3).
- **Q4** Not stated.
- **Q5** Not stated (cabled observatory만 "no restrictions on data storage, data access or power supply", p9).
- **Q6** Not stated (review 성격).
- 참고: LNG 유조선의 10 kn 감속 규칙은 Cornell 보도자료 검색 결과에서만 확인했다 (UNVERIFIED, PDF에 없음).

### B9. Baumgartner & Lin 2019 — BOEM OCS Study 2019-061 (moored DMON/LFDCS, detection range)
- File: `practice/ocean/Baumgartner2019_BOEM2019-061_Buoy/Baumgartner2019_BOEM2019-061_Buoy.pdf`
- Cite: M. Baumgartner, Y.-T. Lin, BOEM 2019-061 (2019)
- **Q1** A7과 같은 시스템이다.
- **Q2** "a monitoring range of 30-40 km over time scales of 24-48 hours" (p11). 사용자는 Coast Guard 사격장 일정 담당 (p9)과 풍력 건설 mitigation이다.
- **Q3** "detecting 68 and 56% of localized calls within 5 km, respectively, and 17 and 25% of localized calls at 15-20 km" (buoy, glider; p10).
- **Q4** Not stated.
- **Q5** "Limitations on power and communications bandwidth ... severely constrain the ability to localize calls from an autonomous platform. ... satellite communications to transmit 12 channels of audio data for processing on shore are extremely expensive and consume considerable energy" (p11).
- **Q6** Species-specific detection range가 "an important knowledge gap" (p10)이다. 2-D particle velocity sensor로 bearing을 얻는 방안을 future development로 제안했다 (p11).

### B10. Indeck et al. 2025 — glider surveillance for NARW spatial management
- File: `practice/ocean/Indeck2025_GliderNARW_Oceanography/Indeck2025_GliderNARW_Oceanography.pdf`
- Cite: K. L. Indeck et al., Oceanography (2025), "Glider surveillance for near-real-time detection and spatial management of North Atlantic right whales"
- **Q1** "A subset of these detection data is sent to shore periodically (e.g., when a glider surfaces), enabling acoustic analysts to validate detected whale calls in near-real time" (p2).
- **Q2** "information on the occurrence and distribution of NARWs in relation to high threat human activities at hourly to daily timescales" (p2). Canada: "Slowdowns are initially triggered for a period of 15 days and apply to all vessels >13 m" (p3). Fishery closure는 "triggered for a period of 15 consecutive days, including a minimum 48-hour gear" removal (p5). US: "154 Slow Zones have been triggered ... 51 (33%) of those Slow Zones were triggered or extended by gliders" (p5). GoSL: "580 glider survey days ... triggering 194 days of dynamic shipping zone slowdowns" (p4).
- **Q3** Cabot Strait: "Despite being a known high-use migratory corridor, we did not acoustically detect any NARWs in near-real time" (p7).
- **Q4** Not stated in this paper.
- **Q5** "the buoyancy pump, which is both energetically costly" (p6, shallow-water 문맥).
- **Q6** "the efficacy of glider detections at achieving conservation goals depends largely on the regional regulatory measures" (p7). US compliance는 "less than 50%"였다 (p7).

### B11. Whoriskey, Davies et al. 2023 — Transport Canada TP 15581 (GoSL gliders, 2022)
- File: `practice/ocean/Whoriskey2023_TP15581_GliderNARW/Whoriskey2023_TP15581_GliderNARW.pdf`
- Cite: F. Whoriskey, K. Davies, A. Comeau et al., Transport Canada TP 15581 (2023)
- **Q1** "A subset of the attribute and detection data (eight kb per hour) can be sent to shore when the glider surfaces approximately every four hours" (p15). "the gliders were configured to surface every four hours" (p14) via Iridium RUDICS.
- **Q2** Transport Canada (regulator): "A 10-knot speed limit in DSZ C was implemented within 24 hours of the real-time detection and remained in effect for 15 consecutive days." (p5).
- **Q3** Daily 기준 false negative는 "5% and 0% in the DSZ and Cabot Strait" (p6)였다. "a 17.9% daily missed detection rate is anticipated ... These rates can be assessed post-recovery of the glider by comparison with the complete raw archival audio data" (p15). Link 쪽: "On August 21st, the glider did not surface for 12 hours due to a suspected Iridium outage. This outage delayed data transmission" (p20). Backlog: "the glider's data backlog could often not be offloaded until it crossed the second shipping lane many hours later" (p33).
- **Q4** Yes, 운용 command이고 횟수가 적혀 있다. Table 7: "Abort managed by the script" DSZ 7 / Cabot 2, "Abort managed by a pilot" DSZ 7 / Cabot 4 (p34). Surfacing waypoint 추가: "On June 7th, a second waypoint was added between these shipping lanes" (p21). Altimeter 설정도 바꿨다: "the depth at which the glider dives was manually programmed by the pilots" (p34). Detection 설정 변경이나 archive audio request는 not stated.
- **Q5** Energy와 link: "file compression ... decreased the operating time for the power-hungry Iridium modem ... the data files recorded by the DMON were unable to be compressed" (p32). Contact 문제: shipping lane 횡단 중에는 "surfaced briefly to obtain a GPS position with no time taken to send data" (p32).
- **Q6** "It is recommended that this approach [second waypoint] be taken with any shipping lane crossings" (p33). Science logging error는 "as-yet-unidentified problem" (p34)이다.

### B12. Davies 2021 — Transport Canada TP 15579 (GoSL glider, 2020)
- File: `practice/ocean/Davies2021_TP15579_GliderNARW/Davies2021_TP15579_GliderNARW.pdf`
- Cite: K. T. A. Davies, Transport Canada TP 15579 (2021)
- **Q1** B11과 같다: "surface every four hours to obtain a GPS fix and connect to Iridium" (p13).
- **Q2** "A 10-knot speed limit in DSZ C was implemented within 24 hours of a real-time detection and remained in effect for 15 consecutive days" (p5). Definite detection은 "seven survey days" (p5)였다.
- **Q3** "the false negative rate for this species at the daily scale was 12.5%" (p3). 이 값은 "comparison with the archival acoustic information on the glider after it was retrieved" (p13)로 얻었다.
- **Q4** Pilot이 "adjusting the thruster, buoyancy engine and rudder parameters as needed" (p15)했다. Detection 설정 변경은 not stated.
- **Q5** Not stated beyond B11.
- **Q6** 좁은 해협에서는 support vessel을 권고했다 (p8, French summary).

---

## 찾았지만 받지 못한 자료 (UNVERIFIED)
- Berger et al. 2016 ESS 본 논문: Wiley가 자동 download를 막았다. EGU abstract로 대신했다.
- Frye et al. Nootka buoy (acoustic-modem OBS + Iridium, 2005/2006): WHOI와 UW server가 HTTP 500을 돌려줬다. 검색 결과 snippet의 "about 544 Kbytes of data were transmitted to shore each day"는 UNVERIFIED이다. Kohler 2020 p8의 Nootka 서술은 확인했다.
- 일본 buoy-OBS (JAMSTEC semi-real-time): 2001년 web page snippet만 찾았다. 거기 적힌 "impossible to perform a true realtime (continuous) ocean bottom observation, because of the limited speed of the communication and the capacity of the power source"는 UNVERIFIED이다. Open-access 논문 PDF는 찾지 못했다.
- Cornell auto-buoy (Spaulding et al. 2009): PDF를 찾지 못했다.

---

## Synthesis

### (a) 문서로 확인된 user need 중 latency가 약 1주 이하인 것 (누가 요구하는가)
- Tsunami warning center (NOAA): reporting delay "<2 min" (González 2005 p5) 또는 "<3 minutes" (Meinig 2005 p6), status 보고 "<6 hours", data return ">80%". Forecast는 "within 5–10 min" (Angove 2019 p5).
- Hazard agency와 일부 seismologist: "minutes to a few days" (Kohler 2020 p5). Survey 55명 중 latency로 "seconds" 8.9 %, "tens of seconds to days" 21.4 %, "weeks to months OK" 69.6 % (supplement p7).
- Right-whale manager (Transport Canada, DFO, NOAA, USCG): Canada는 detection 후 "within 24 hours" 안에 10 kn 감속을 15일간 건다 (TP15581 p5). DFO closure도 15일이다 (Indeck p5). USCG는 하루 1회 analyst 검토 결과로 훈련을 미룬다 (Baumgartner 2019 p2, p13). 정보 수요는 "hourly to daily" (Indeck p2), monitoring range "24-48 hours" (BOEM p11)이다.
- MERMAID tomography 사용자: "within hours or days" (Simon 2021 p1)는 제공된 latency이다. 요구 사항으로 적힌 것은 아니다.

### (b) 현재 운용이 실패한 곳 (수치)
- MERMAID P0023: buffer에 213개 event가 있었지만 전송된 것은 10개였다 (Pipatprathanporn p2). 회수 뒤에야 알았다.
- SPPIM: M5–5.9 event를 하루 약 4개씩 놓쳤다 (Simon 2022 p11). Indian Ocean swarm은 buffer overflow 때문에 놓쳤다 (Sukhovich p3).
- DMON/LFDCS: pitch track 중 16–20 %만 전송됐다. Daily miss는 12–42 % (buoy)와 17–24 % (glider)였고, right whale miss의 67 %는 8 kB/h cap 때문이었다 (Baumgartner 2019 p7, 2020 p6–p8).
- DART: 3 cm 아래 2 cm 파가 Oahu에서 40 cm가 됐다 (Meinig p3). 2003년 station 46404의 data return은 42 %였다 (González p6).
- QUEphone detector: miss 25 %, false alarm 52 % (Matsumoto p4).
- 회수형 OBS: seismometer yield 80 %. Logger 고장, battery 소진, clock 정지는 회수 뒤에 발견됐다 (Stähler p1, p7–p8).

### (c) 배치 후 on-board 저장분 retrieval 또는 re-detection
- Retrieval
  - MERMAID: 1-yr buffer request 기능이 있고 "done with success"라고 적혀 있다. 횟수는 not stated (Simon 2022 p6, Simon 2021 p9).
  - DART II: "Download one hour of high frequency data" command가 있다 (Meinig p10). 운용 빈도는 not stated.
  - Wave Glider OBS: "1 hour/day of 40 sps data-on-demand"는 계획이다 (Berger 2016).
  - Nootka: "user-specified segments" (Kohler p8).
- Re-detection (원격 parameter 변경)
  - MERMAID Indian Ocean: filter를 0.1에서 1.0 Hz로 바꿨고 false trigger가 줄었다 (Sukhovich p3–p4).
  - DART II: threshold를 30–90 mm 범위에서 바꿀 수 있다 (Meinig p10).
  - 이미 저장된 data에 detector를 다시 돌린 사례는 어느 문서에도 없다.
- DMON 계열의 archive audio는 모두 회수 뒤에만 쓰였다.
