# 1203 Field practice survey: telemetry-poor polar and remote land nodes

Date: 2026-12-03. Scope: polar and remote land nodes that record seismic, infrasound, vibration or environmental-acoustic signals and keep the raw record on board. No EEG/ECG or medical sources. This file reports facts only. It does not argue for any method.

How this was done
- All PDFs were read as text with `pdftotext` (untrusted data; nothing was executed). Page numbers are **PDF page indices** (for slide decks, the slide number; for posters, p1).
- Existing sources: `tmp/me/paper/refs/deploy/`. New downloads: `tmp/me/paper/refs/practice/land/<ShortName>/`.
- Two new items are conference abstracts that exist only as HTML pages (Erebus EGU20/23, Hamilton EGU23). They are marked "HTML abstract". There is no page number.
- UNVERIFIED = seen only in a search-engine snippet or not found in the PDF text.
- Out of scope and skipped: the marine items in `deploy/` (MERMAID, DART, QUEphone). Also skipped: `practice/land/Badoux2009_Illgraben/` (the download was an HTML landing page, not the PDF, so it was not used).

Shorthand: SOH = state of health; SBD = Iridium Short Burst Data; RUDICS = Iridium Router-Based Unrestricted Digital Internetworking Connectivity Solutions (a dial-up data link); sps = samples per second.

---

## A. Existing sources (deploy/)

### A1. Barstow et al. 2018, EGU abstract (PASSCAL SOH)
File: `refs/deploy/Barstow2018_PASSCAL_SOH_EGUabs.pdf`. Citation: Barstow, Beaudoin, Carpenter et al., "Portable Seismic Station State-of-Health Monitoring and Data Management", Geophys. Res. Abstr. 20, EGU2018-2603.
- Q1: SOH only, over Iridium SBD: "for high-latitude deployed stations, an Iridium based short burst data modem that provides SOH information to users to aid in service trip planning." (p1). Bytes per day and cost are not stated.
- Q2: The users are the service teams: "Given the infrequency of these service trips it is imperative that the service teams have the tools necessary to assess station health efficiently and effectively." (p1). No latency number.
- Q3: Not stated.
- Q4: Not stated.
- Q5: Infrastructure and budget: "Portable seismic experiments typically do not have the infrastructure or resources to telemeter data in real time. Stations are designed to be standalone and record data to onsite media. Infrequent service trips, their frequency dependent on sample rate, storage size and budgetary constraints" (p1).
- Q6: Not stated.

### A2. Beaudoin et al. 2009, EGU abstract (PASSCAL polar)
File: `refs/deploy/Beaudoin2009_PASSCALPolar_EGUabs.pdf`. Citation: Beaudoin, Parker, Bonnett, Tytgat, Anderson, Fowler, "Autonomous, Continuously Recording Broadband Seismic Stations at High-Latitude", EGU 2009.
- Q1: An SOH Iridium modem is one of four design elements: "a state-of-health (SOH) Iridium modem" (p1).
- Q2: Not stated.
- Q3: "successfully recorded continuous seismic data during both years with data recovery rates of ~90%" (p1).
- Q4: Not stated.
- Q5: Energy and weight: "premised on a 2W autonomous system recording to local media capable of lasting two years without service" (p1). Also: "deployed with approximately 2000Ah of battery capacity and weighs ~225 kg" (p1).
- Q6: "Continued development on Iridium communications for partial or complete data transmission is ongoing" (p1).

### A3. Carpenter et al. 2015, poster (PASSCAL Polar)
File: `refs/deploy/Carpenter2015_PASSCALPolar_poster.pdf`. Citation: Carpenter, Hebert, Bloomquist, Childs, Leiker, "Portable Seismological Instrumentation for Polar Environments", IRIS PASSCAL poster.
- Q1: Two modem classes. XI-202: "SBD only (SOH and very small data samples)". XI-100: "Real-time RUDICS capable" (p1).
- Q2: Not stated.
- Q3: Not stated.
- Q4: Not stated.
- Q5: Link and energy: "Iridium satellite telemetry is the only form of communication available at extreme latitudes ... maximize the reliability, throughput and capability of this limited technology while minimizing power requirements" (p1). Also: "Batteries being the heaviest and often most expensive aspect of an autonomous seismic station ... operate year-round seismic stations on as little as a 1.5 Watt average power draw" (p1).
- Q6: Not stated.

### A4. PASSCAL polar brochure
File: `refs/deploy/PASSCAL_PolarBrochure.pdf`. Citation: IRIS PASSCAL Polar Program brochure (undated).
- Q1: "Low power Iridium-based satellite telemetry for state-of-health, control and data recovery" (p1 of 2).
- Q3: "Data recovery rates for continuous, year-round recording exceeds 90%" (p1).
- Q2, Q4, Q6: Not stated.
- Q5: The environment is the stated constraint: "temperatures that drop to -85°C, up to 6 months of darkness, winds up to 130 mph ... pushes the limits of batteries, electronics, logistics support and field personnel" (p1).

### A5. Childs, Reusch, Beaudoin 2014, SSA poster (GLISN RUDICS)
File: `refs/deploy/Childs2014_GLISN_RUDICS_SSAposter.pdf`. Citation: Childs, Reusch, Beaudoin, "Running realtime, year-round seismic stations across the Greenland Ice Sheet", SSA 2014 poster. All quotes are from p1.
- Q1:
  - Old model: "telemetry from cold and very remote sites has been utilized only to transmit limited State Of Health (SOH) packages and to allow limited remote command-and-control ... Data were recovered by making an on-site visit every 1-2 years."
  - SBD SOH: "SOH information delivered via Iridium Short Burst Data (SBD) every 15 mins".
  - Phase 1 RUDICS: "Automated collection (3 sessions/day) of all continuous SOH and 1 sps seismic waveform data", with "modem transmission time of 1-3 hrs per day".
  - Phase 2: "realtime at 20 and 1 sps on 3 channels". Capacity: "sustainable average bandwidth observed is 240-260 bytes/s ... a peak of 20 MB/day ... existing data loads per station are ~9-10 MB/day".
- Q2: Data go to IRIS DMC: "Antelope allows easy realtime distribution of data to the IRIS Data Management Center". The users are network operators and science users. No latency requirement number.
- Q3:
  - "During a RUDICS transmission session, the B44 datalogger sometimes reboots leading to data loss. Cause of problem is yet to be resolved."
  - "[RUDICS] was shut off at DBG, ICESG, and SOEG for several months due to spontaneous B44 reboots. This forced outage is not included in the statistics."
  - Link breaks: "telemetry link breaks occur normally 30-80/day".
  - Return: "The data return rate for all stations is greater than 93%."
- Q4: Yes. Operators pull stored windows on demand and reconfigure remotely.
  - Windows: "Limited higher sample rate data can be pulled on-demand to capture events of interest"; "Phase 1 provides near realtime 1 sps data with the option to retrieve limited windows of higher sample rate data". There is also a figure caption: "Pulling data stored on station-side media over a Phase 2 full-time-transmitting RUDICS station."
  - Remote change: "4 of the 6 seismic stations were remotely modified to extract data in realtime"; "RUDICS provides the option to remotely adjust short or long-term changes in data collection strategy by reconfiguring the station-side hardware"; "firmware upgrades and complete hardware reconfiguration of the Quanterra Q330 and B44".
  - Duty cycle by command: "An SBD message is sent to the XI-100B with a 'RUDICS-On' timer value."
  - The poster does not give how often windows were requested.
- Q5: Energy and link: "Moving more data requires more on-site power; this increases the engineering and logistical challenges for autonomous stations in the cold winter months". Also: "Modem can be shutoff during the dark winter months and data from winter can be recovered in the Spring". Network access: "routed through the DOD gateway ... makes troubleshooting of unexplained telemetry outages very difficult".
- Q6: The B44 reboots and the Q330 serial failures are "yet to be resolved". Also: "B44 hangs during RUDICS data requests leading to increased telemetry uptime".

### A6. Clinton et al. 2014, Eos (GLISN)
File: `refs/deploy/Clinton2014_GLISN_Eos.pdf`. Citation: Clinton et al., "Seismic Network in Greenland Monitors Earth and Ice System", Eos 95(2), 13-14.
- Q1: "In the most remote regions, data sampled at 1 sps are retrieved using Iridium satellite modems, with the complete data set retrieved during maintenance visits. Elsewhere, the full data stream is transmitted in near-real time." (p2)
- Q2: The goal is "delivering open data in near-real time" (p1). The users are glacial-earthquake and tectonic studies: "automatic detection of calving events" and "improved the detection capability for tectonic earthquakes" (p2). No latency number.
- Q3: "Data return rates average more than 95%." (p2)
- Q4, Q6: Not stated.
- Q5: Not stated explicitly.

### A7. GLISN status poster 2011 (IUGG)
File: `refs/deploy/GLISN2011_StatusPoster_IUGG.pdf`. Citation: Anderson, Childs, Nettles et al., "The Greenland Ice Sheet monitoring Network (GLISN)", IUGG 2011 poster. All quotes from p1.
- Q1: "At those sites with no ADSL (7 sites), we are developing an Iridium RUDICS telemetry system, integrated with the Q330 DAS to allow real time data flow".
- Q2: Design goal: "real time telemetry, robust operations to allow continuous data recovery throughout the year, deep archive on site to ensure a complete data set if there are telemetry gaps". Target signals: "'glacial rumbling' ... extraordinarily long duration (10-40 minutes) ... occur about once every two days".
- Q3, Q4, Q6: Not stated.
- Q5: Not stated.

### A8. PASSCAL 2016, Polar Technology Conference slides
File: `refs/deploy/PASSCAL2016_PTC_RemoteSeismicStationTech.pdf`. Citation: IRIS PASSCAL Polar Group, "Advances in Remote Seismic Station Technology", PTC 2016.
- Q1: Iridium Pilot test: "4 25 minute sessions per day ... 11.7 MB/day moved" (slide 9). This is compared with "~250 Bytes/sec running to RUDICS on current hardware (XI-100)" (slide 7).
- Q1 cost: "Estimated annual costs based on average Antarctic data production of 7.8Mbyte/mo. at 40 and 1Hz 3ch seismic data + SOH (~237Mbyte/mo)... Cost/year 1 unit: $8550 (based on published rates)" (slide 10). [The slide prints both 7.8 MB/mo and ~237 MB/mo, as quoted.]
- Q2: Not stated.
- Q3:
  - Winter loss on the East Antarctic plateau: "Year round stations operating on the East Antarctic Plateu experience data gaps and poor clock quality during the winter months ... resulting in weeks or even months of data that is discontinuous to the point of being unusable (AGAPs)." (slide 20)
  - Ross Ice Shelf array: "44 RIS Enclosure Systems ... >95% data return ... ~4 sites had issues during AGM-Li switching transition ... 1 baler failure resulting in ~1 mo. Data loss" (slide 26). These numbers were known at the 2015/16 service visit.
- Q4: RUTUS software: "Automatic modem configuration server ... (continuously checks modem config states and adjusts ...)" (slide 14). Planned: "Capability to configure groups of modems via a single submit" (slide 15). No data-request frequency is given.
- Q5: Energy: "1.8W average over 24hr period; 25.4W Average recorded power when Pilot is on" (slide 9). Throughput: "The Q330 digitizer-server is the primary throughput restriction, being designed for minimum latency NOT maximum throughput" (slide 11). Cold: "Antenna unit shuts off at -40C" (slide 11).
- Q6: "Further testing and optimization is warranted" (slide 11).

### A9. White et al. 2008 and 2009, PTC slides (UNAVCO/PASSCAL MRI)
Files: `refs/deploy/White2008_UNAVCO_PASSCAL_MRI_PTC.pdf`, `refs/deploy/White2009_UNAVCO_PASSCAL_MRI_PTC.pdf`. Citation: White, Johns, Parker, Bonnett, Anderson, "GPS / Seismic Remote Stations MRI Project", PTC 2008 and 2009. Note: most of the data are GPS. The power and communication platform is shared with seismic stations.
- Q1: "Iridium data retrieval: 1 MB/day" (2008 slide 8). "1 MB is ~2 hrs connect/day, but remote modem ON 12 hours/day (bad comms link or data catchup)" (2009 slide 5).
- Q2: Not stated.
- Q3:
  - "80% data retrieval (75% near-real time). 8% more still may be retrievable." for Antarctica (2009 slide 3).
  - "77% data retrieval (74% near-real time). 17% more still may be retrievable." for Greenland (2009 slide 3).
  - "10/05-03/08: power & comms up 83% of time" (2008 slide 10).
  - "Prototype fielded at Miller Range Antarctica Jan. 2008. Lost comms during major storm. Why? ... Either way this sucks." (2008 slide 15)
- Q4: The download scripts do catch-up: "Robust download scripts cleanly handle call drops, comms errors, file catchup" (2008 slide 8).
- Q5: Energy: "Full data retrieval with remote modem powered off 50% of time (save ~0.4W)" (2008 slide 8). The duty cycle is "New Iridium timer, 24 hrs on/24 off: system now ~4.5W instead of ~5.2W" (2008 slide 3).
- Q6: "Modem-to-modem comms not optimal. RUDICS preferable" (2009 slide 20).

### A10. Bayou 2014 and 2016, PTC slides (UNAVCO Polar, POLENET)
Files: `refs/deploy/Bayou2014_UNAVCO_PolarPower_PTC.pdf`, `refs/deploy/Bayou2016_UNAVCO_PolarPower_PTC.pdf`. These are GPS networks on the same platform.
- Q1: "About 1W for 1Mb data download per day" (2014 slide 15). "RUDICS ... <1 W for 1Mb data download per day" (2016 slide 14).
- Q3: "Overall Data Return (March 2014): ANET: 89.2% GNET: 91.6%" (2014 slide 7). "Overall Data Return (Feb. 2016): ANET: 88.5% GNET: 89.2%" (2016 slide 7).
- Q2, Q4, Q6: Not stated.
- Q5: Energy per MB, as quoted above.

### A11. Behar 2014, PTC slides (Iridium SBD instruments)
File: `refs/deploy/Behar2014_IridiumSBD_PTC.pdf`. Citation: Behar, "Recent Polar Instrumentation Developments Using Low Cost, New Access Methods via Iridium SBD", PTC 2014. These are glacier and hydrology instruments, not seismic, but they show SBD practice.
- Q1: "Data per day: 360 bytes ... Download/receive frequency: Once per day ... Iridium Modem, 9601 SBD Transceiver" (slides 9, 11). GPS over SBD: "~1mbyte/day ... Every 4-5 mins" (slide 10).
- Q1 cost: "Cost: Unit ~3K, Subscription $30/month" (slide 8).
- Q4: "Two way comms. for setting any update rate" (slide 8). "Controllable to change reporting rate" (slides 16, 17). On the volcano unit (BENTO): "'Burst mode' = collection every min/5 mins" (slide 7).
- Q2, Q3, Q6: Not stated.
- Q5: Not stated.

### A12. Werner-Allen et al. 2006, OSDI (Reventador volcano WSN)
File: `refs/deploy/volcano_osdi06.pdf`. Citation: Werner-Allen, Lorincz, Johnson, Lees, Welsh, "Fidelity and Yield in a Volcano Monitoring Sensor Network", OSDI 2006.
- Q1: "Due to limited radio bandwidth ... it is infeasible to continuously transmit the full-resolution signal. Instead, we rely on triggered data collection" (p2). The design: "If enough nodes trigger in a short time interval, the base station attempts to download the last 60 sec of data from each node" (p3).
- Q2: Seismologists: "During the deployment, the seismologists were eager to see the collected signals" (p15). Also: "geophysicists are accustomed to obtaining complete signals" (p15). Conventional practice: "data must be retrieved manually from each station every few weeks" (p2).
- Q3:
  - Expert comparison: "during this 24-hour period, a total of 589 events were recorded by the broadband sensors. During the same time, the sensor network triggered on just 7 events, suggesting that our detection accuracy is very low (about 1%)". For SNR ≥ 10 events while operational: "the network's detection accuracy is still only about 5%" (p7).
  - Blind time during download: "During the Fetch cycles on August 15, the broadband stations recorded 42 events, 24% of the total events detected" (p7). Also: "we missed a number of impressive back-to-back eruptions" (p6).
  - These losses were found only after the deployment, by comparison with broadband stations.
- Q4: Yes. The base station requests stored windows by command: "The base sends each node a command to temporarily stop sampling, ensuring the event will not be overwritten ... The node reads the requested block from flash" (p4). Latency: "Node 200 had a median Fetch latency of 94 sec, while node 214 had a median latency of 409 sec, about 63 sec per hop" (p8). Detection parameters were never changed in the field: "These parameters were chosen prior to the deployment ... We did not experiment with modifying them in the field" (p7). Commands existed: "start or stop data sampling, and set various software parameters" (p3).
- Q5: Bandwidth ("less than 100 Kbps", p2) and energy: "A primary concern for future work is reducing power consumption" (p15).
- Q6: "our event detection parameters require tuning to capture more signals" (p15). On Fetch: "may necessitate a redesign" (p8). Also: "We plan to add [simultaneous sample and download] in the next version" (p7).

### A13. Lopes Pereira et al. 2014, NHESS (volcano WSN, MIA-VITA)
File: `refs/deploy/LopesPereira2014_VolcanoWSN_NHESS.pdf`. Citation: Lopes Pereira et al., "A wireless sensor network for monitoring volcano-seismic signals", NHESS 14, 3123-3142.
- Q1: Two modes: "storing data locally for later analysis or by continuously transmitting it in real time to a remote laboratory" (p1).
- Q2: Field personnel: "the monitoring system should enable personnel in the field to be able to observe quickly and effectively the status of the various nodes" (p8). No latency number.
- Q3: A prior system's loss: "the limited resources of each node only allowed the recording of 20 min worth of data, and only transmitted one event at a time. In one of the deployments at the volcano, these properties resulted in the loss of data recordings of a giant explosion. This was due to a smaller, non-interesting eruption that preceded the larger eruption and occupied the network while the larger eruption occurred" (p2).
- Q4: Not stated for this system. The requirement is "the network state, either remotely or in the field" (p3).
- Q5: Cost and maintenance are the stated design drivers: "flexibility, adaptability, ease of deployment and maintenance, low cost" (p3).
- Q6: Not stated in the parts read.

### A14. Meyer et al. 2019, arXiv (event-triggered geophones, Matterhorn)
File: `refs/deploy/Meyer2019_EventTriggeredCNN_Matterhorn_arXiv.pdf`. Supplement: `practice/land/Meyer2019_EGUabs/egu2019-16940.pdf` (EGU2019-16940).
- Q1: Event features only: "(event timestamp, positive/negative threshold trigger counts, event duration, peak amplitude, position of peak amplitude) are assembled into a data packet that is queued for transmission ... along with further health and debug data packets" (p5). The raw waveform stays on SD: "in SD card storage until the signal remains below the trigger threshold values" (p5).
- Q2: Rescue and hazard managers: "if humans are present in a hazard zone they should be warned and a search and rescue mission should be dispatched immediately" (p2). No latency number.
- Q3: Not quantified. The paper states that the reduced information "comes at a price: false positives and the inability to characterize events further" (p2).
- Q4: Thresholds can be changed remotely: "An ultra low-power threshold detection circuit can be configured via a wireless sensor network" (EGU abstract, p1). Prior systems: "provide the option for remote data download or transmit short, event-triggered segments" (p2). No frequency or result of such commands is given.
- Q5: Bandwidth and energy: "transmitting the raw sensor data of each detected event in real-time for many sensor is infeasible due to bandwidth and energy limitations" (p4). Lifetime: "∼1.5 years using a standard D-size lithium battery" (p10).
- Q6: "a labelled dataset including every rockfall during a substantial [period] ... does not exist (worldwide)" (p8).

---

## B. New sources (practice/land/)

### B1. PASSCAL 2013, PTC slides
File: `practice/land/PASSCAL2013_PTC/epic2713.pdf` (EPIC webfm_send/2713). Citation: IRIS PASSCAL Polar Group, "Advances in Remote Seismic Station Technology", PTC 2013 (date inferred from the content: "2013-2014 Installations").
- Q1: "From servers at UNAVCO and PASSCAL 1-3 Mb of data per day is recovered from each station. This includes a transmit byte overhead ranging from ~16-20 %." (slide 4). RUDICS is "A SLOW 2400 BAUD Ethernet connection which allows remote: 1. Collection of Quasi-Real-Time, low sample rate data. 2. Instrumentation command, control and high resolution SOH monitoring." (slide 3)
- Q2: "Data recovery is near 100% and piped directly to the IRIS Data Management Center for immediate access by the Scientific community." (slide 4)
- Q3: Not stated.
- Q4: In development: "Developing schemes for single event higher sample rate downloads." (slide 6)
- Q5: Energy: "Current modem Tx on time for the seismic stations range from 2-3 hours/day requiring 0.8 to 1.25 Ah of battery power. In this mode a station requires a 50% increase in battery bank size over the standard iridium SOH-only telemetry." Link: "RUDICS Data download rate peaks at ~300 Bytes/s." (slide 5)
- Q6: Same as Q4 (event download scheme still in development).

### B2. Carpenter 2015, IRIS TIM slides "Low Power World Wide Telemetry"
File: `practice/land/Carpenter2015_TIM/carpenter2015tim.pdf`. Citation: P. Carpenter, IRIS Instrumentation Services TIM, 2015-04-28.
- Q1:
  - Fleet: "133 Telemetered Stations; XI-202 - 65; XI-100(b) - 68" (slide 2).
  - SOH tier: "XI-202 Iridium modem ... Low cost command & control plus SOH ~$2000 ... 70 deployed in the Arctic & Antarctica" (slide 3).
  - RUDICS: "300 Bytes/s data rate allows for 1MB/hour of real time data" (slide 4). "Greenland – 15 stations moving up to 20MB/day; Antarctica '13-'14 – 2 stations moving 9MB/day" (slide 9).
  - Pilot pricing: "1,000 Mb/month - $1,500/month commercial rate; 400Mb/month - ~$600/month" (slide 11).
- Q2: "All data is available to researchers in real time at the IRIS DMC" (slide 7).
- Q3: "Eleven GLISN sites ran all year with RUDICS and 99% data recovery" (slide 7).
- Q4: "In depth command and control ... RUDICS can be turned on/off to conserve power" (slide 9). RUTUS has "On/Off for temperature, voltage, data moved" (slide 7). No request frequency is given.
- Q5: Energy per mode: "SOH and 1Hz data on three channels (in the field) – 1.45W; SOH and 20Hz on three channels ... – 2W; SBD mode (in the field) – 10mW" (slide 9). Pilot: "Transmitting 1 to 2 hours per day to maintain 100SPS; 18 to 31 Watts" (slide 11).
- Q6: "Complex, inaccessible network makes troubleshooting and bug fixing difficult; DOD black box – networks can be brought down inexplicably; Drop outs, slow link" (slide 9).

### B3. Mt Erebus seismic/infrasound network, EGU abstracts (HTML abstract)
Files: `practice/land/Erebus_EGU20/egu20-1950.html`, `practice/land/Erebus_EGU23/egu23-9287.html`. Citations: Beaudoin et al., EGU2020-1950, doi:10.5194/egusphere-egu2020-1950. Cramer et al., EGU23-9287, doi:10.5194/egusphere-egu23-9287.
- Q1: "Station state-of-health will be monitored at the EarthScope Primary Instrument Center ... and low sample rate (20 sps) broadband data are transmitted by Iridium modems and captured in near-real time. Higher sample rate (100-200 sps) data are recorded locally and collected annually during the austral summer." (EGU23). The instrument package includes infrasound: "a data logger recording broadband seismic and infrasound data" (EGU23).
- Q2: Purpose: "to provide a baseline measurement of volcanic events and act as a fiducial array for future experiments" (both).
- Q3: Not stated.
- Q4: Not stated.
- Q5: Energy: "Station power systems need to have enough capacity to winter-over for roughly 6-months without recharge" (EGU20).
- Q6: Not stated.

### B4. Hamilton et al. 2023, EGU abstract (Nanometrics; HTML abstract)
File: `practice/land/Hamilton2023_EGUabs/egu23-16722.html`. Citation: Hamilton, Pigeon, Parker, Perlin, Laporte, "Cost Efficient Station Monitoring and Remote Data Retrieval for Portable Seismic Stations", EGU23-16722. Note: this is a vendor abstract.
- Q1/Q2: "Remote monitoring provides intra-deployment visibility of system performance to allow prompt detection, and subsequent resolution, of faults which may otherwise go undetected for the duration of the deployment ... Waveform data retrieval allows intra-deployment quality control (QC) and can enable faster science."
- Q4/Q5: "These tradeoffs may drive a system implementation that limits remote retrieval to low resolution data or, in other use cases, restricts the retrieval of full resolution waveform data to specific periods of interest only." Also: "In the case of deployments in harsh environments, such as polar or ocean bottom environments where field visits are cost prohibitive or may not be possible, even high cost remote retrieval of a complete data set may be preferable".
- Q3, Q6: Not stated.

### B5. Cameron et al. 2018, Frontiers in Earth Science (AVO forecast timeliness)
File: `practice/land/Cameron2018_AVO/cameron2018.pdf`. Citation: Cameron, Power, Lyons et al., "Alaska Volcano Observatory Alert and Forecasting Timeliness: 1989-2017", Front. Earth Sci. 6:86, doi:10.3389/feart.2018.00086.
- Q1: Not stated as bytes. A volcano counts as monitored only with telemetry: "AVO has required a minimum of four operating instruments with stable telemetry at a volcano to consider it 'seismically monitored'" (p3).
- Q2: The users are AVO and its aviation partners (FAA, NWS) (p3-4). Measured delays:
  - "The average notification delay for non-seismically monitored 'Detect Only' eruptions ... is 6 days ... the average notification delay for seismically-monitored 'Detect Only' eruptions is 2 days (excluding a 76-day delay outlier ...)".
  - Recent decade: "only one non-seismically monitored eruption (notification delay of 9 days; Bogoslof 2016–2017), and the average delay for seismically monitored eruptions drops to ¼ day." (p11)
- Q3: "For 32 eruptions at volcanoes without functioning local seismic networks, the forecasting success rate is much lower (2, 6%...)" (p1). One station is listed as "Instrumented fall 2005; intermittent telemetry" (p2, network table).
- Q4: Not stated.
- Q5: Not stated as a link constraint. Sensor distance is noted: forecast successes "have seismometers within 2 km of the vent" but the others have "seismometers more than 4 km from the vent" (p11).
- Q6: "More proximally-located sensors and data types are likely needed to forecast eruptive activity at frequently-active, more mafic volcanoes" (p1). Also: "difficulty persists in detecting subtle precursory activity at frequently active volcanoes" (p1).

### B6. Ewert, Guffanti, Murray 2005, USGS OFR 2005-1164 (NVEWS)
File: `practice/land/Ewert2005_NVEWS/ewert2005.pdf`. Citation: "An assessment of volcanic threat and monitoring capabilities in the United States: Framework for a National Volcano Early Warning System", USGS Open-File Report 2005-1164.
- Q1: Not stated as bytes.
- Q2: Aviation need: "the aviation sector's stated need that air traffic control centers be notified by a volcano observatory of an ash-producing eruption within five minutes of the start of the eruptive event (Salinas and Watt, 2004)" (p10). Level 3 definition: "ability detect and track pre-eruptive and eruptive changes in real-time ... Network with 3-4 near-field stations and a total of at least six within 20 km of vent" (p20).
- Q3:
  - Mount St Helens 2004: "Broadband seismometers ... were borrowed and hurriedly installed; however, data from these instruments was not available in real time because the telemetry infrastructure for these new instruments was lacking." (p13)
  - Anatahan 2003: "Hours elapsed from the eruption's onset to the issuance of the first warning to aviation" (p27).
  - Coverage: "19 high- and moderate-threat volcanoes in Alaska and the CNMI that have high aviation threat scores (>15) and no real-time ground-based monitoring" (p27).
- Q4: Not stated.
- Q5: Telemetry infrastructure, as in Q3 (p13).
- Q6: The report as a whole is a gap analysis. One example: "as earthquake activity increased many seismic signals went off scale" (p13).

### B7. Weber et al. 2019, ESSD (Matterhorn Hörnligrat decade)
File: `practice/land/Weber2019_Matterhorn/weber2019.pdf`. Citation: Weber, Beutel, Da Forno et al., "A decade of detailed observations (2008-2018) in steep bedrock permafrost at the Matterhorn Hörnligrat", ESSD 11, 1203-1237. Note: this site has a WLAN/fiber backhaul, so it is not telemetry-poor at the base station.
- Q1: "Data are forwarded to a central data sink, a base station, connected to the Internet with a period of 30 s." (p5) Seismometer data: "Since the end of 2018 these data have been propagated automatically to the Swiss Seismological Service (SED)" (p15).
- Q2: Not stated as latency.
- Q3:
  - "a (then significant) data gap from June to August 2009 is visible in some of the thermal and crackmeter data due to a failure in the cooling system of the server room" (p8).
  - AE/MS data are excluded from the dataset: "the acoustic emission and microseismic (AE/MS) data from the Matterhorn ... are not included ... putting all this into a single publication/data set would have simply been overwhelming" (p21).
- Q4: Cameras are commanded remotely: "The schedule and parameters for taking pictures can be remotely managed" (p14). The node buffer holds data back: "In cases of network congestion or loss of connectivity ... data are kept back on local storage on every node using a mechanism called backpressure" (p5).
- Q5: Energy: "power envelope of about 150 µA ... up to seven years based on a single D-size LiSOCl2 cell" (p5).
- Q6: "the need for tight integration and synchronization of storage resources at all levels of a networked sensing system" (p8). Also: "make-or-buy decisions are frequently re-visited and there is no ready-made kitting" (p21).

### B8. Lesmeister et al. 2026, Conservation Science and Practice (Iridium acoustic ASU)
File: `practice/land/USFS_SatAcoustic/usfs81194.pdf`. Citation: Lesmeister, Wert, McCafferty, Rugg, "Implementing real-time acoustic monitoring for conservation: A case study using edge computing and satellite transmission", Conserv. Sci. Pract., doi:10.1111/csp2.70301. Remote old-growth forest, Pacific Northwest, USA.
- Q1: Detection summaries and status over Iridium: "ASUs successfully transmitted detection summaries and system status" (p1). The table lists "Satellite communication: Yes (Iridium network)" (p3). Summaries are produced after each recording slot: "averaging 25–30 min for the longest recording slots ... (i.e., 4 h). The summary messages were queued for satellite uplink" (p2). Bytes and cost are not stated.
- Q2: The users are conservation managers with "time-sensitive conservation efforts" (p1). No latency number.
- Q3:
  - On-board detections vs post-retrieval analysis: "onboard ASU processing produced 86,936 detection clips, representing approximately 40% of the 216,706 clips generated from ARU recordings processed after retrieval" (p5).
  - "the mean ASU detection rate represented approximately 58% of that recorded by the ARUs" (p4).
  - Conventional units: "devices malfunction or run out of power in the field without notice until retrieval" (p2).
- Q4: Configuration is sent by satellite: "Configurations were transmitted via satellite or installed manually via USB drive" (p4). Limitation: "reliance on static clock times rather than adaptive scheduling" (p4).
- Q5: Energy and weight: "Battery life and recording durations were also somewhat shorter for ASUs than ARUs, reflecting the higher energy demands of onboard processing and satellite transmission" (p5-6). Battery life: "34 to 56 recording days (mean = 47 days)" (p4).
- Q6: Noise floor and microphone hardware: "specific areas for hardware refinement, including improved microphone sensitivity, internal noise insulation" (p5-6). Size and weight are also named.

### B9. Anderson, Johnson, Bowman, Ronan 2018, SRL (Gem infrasound logger)
File: `practice/land/Anderson2018_Gem/gem2018.pdf` (OSTI accepted manuscript SAND2017-3152J). Citation: "The Gem Infrasound Logger and Custom-Built Instrumentation", Seismol. Res. Lett. 89(1), 153-164.
- Q1: No telemetry. Data stay on SD: "writes decimated output to the SD card at 100 Hz. State-of-health, GPS location, and GPS time data are also collected and written to disk periodically" (p3).
- Q2: The users are campaign volcano infrasound researchers, with deployments "typically days to weeks" (p1).
- Q3: Found after retrieval: "Gems occasionally failed to detect data from the GPS and infrasound data were recorded without timing information" (p7).
- Q4: Not possible (no link).
- Q5: Energy: "the Gem runs for 2-4 weeks when powered by three alkaline D-cells" (p5).
- Q6: Not stated beyond the noise reduction work ("To reduce noise further in future versions", p5).

### B10. Oliver et al. 2018, Science Advances (Arctic bioacoustics)
File: `practice/land/Oliver2018_ArcticAcoustic/oliver2018.pdf`. Citation: Oliver et al., "Eavesdropping on the Arctic: Automated bioacoustics reveal dynamics in songbird breeding phenology", Sci. Adv. 4, eaaq1084.
- Q1: No telemetry is described. "We programmed autonomous acoustic recorders to collect 1200 hours" (p3).
- Q2: Users are phenology researchers. Analysis happens after the season. No latency.
- Q3: Not stated.
- Q4: Not stated.
- Q5: Data volume and analysis: "recorders typically generate enormous data sets too large to listen [to]" (p1).
- Q6: "The enormous data sets that autonomous recorders typically generate demand automated analyses that remain largely undeveloped" (p1).

### Not downloaded (UNVERIFIED)
- POLENET field-season page (polenet.org, 2024-2025). A search snippet says a seismic storage drive last serviced in 2017-18 returned 7 years of stored data. The page could not be fetched (TLS error). UNVERIFIED.
- EPIC POLENET page: "95% of expected annual data was recovered from 5 serviced stations". From a search snippet only, HTML. UNVERIFIED.

---

## Synthesis

**(a) Documented needs with latency under about a week**
- Aviation (cited by USGS): eruption notice "within five minutes" of onset (Ewert 2005, p10).
- AVO measured notification delays (Cameron 2018, p11):
  - 6 days without a local seismic network and 2 days with one (older period);
  - ¼ day for seismically monitored eruptions in 2007-2017.
- Polar network operators and service teams need SOH during the deployment:
  - SBD every 15 min (Childs 2014);
  - "to aid in service trip planning" (Barstow 2018).
- GLISN/PASSCAL deliver 1 or 20 sps data in near-real time to IRIS DMC "for immediate access by the Scientific community" (PASSCAL 2013, slide 4).
- Seismologists at Reventador "were eager to see the collected signals" during the deployment (Werner-Allen 2006, p15). No number is given.
- Conservation managers: no number is given (Lesmeister 2026).
- Not found: any stated number for how soon polar seismologists want high-rate waveforms. UNVERIFIED.

**(b) Where current practice fails, with numbers**
- Reventador on-board trigger:
  - caught about 1% of the 589 events picked by an expert (about 5% at SNR ≥ 10);
  - 24% of events fell inside the download blind time (Werner-Allen 2006, p7).
- A prior volcano WSN lost a "giant explosion" while it was busy sending a smaller event (Lopes Pereira 2014, p2).
- Volcanoes without local telemetered seismic networks: 2 of 32 eruptions forecast (Cameron 2018, p1).
- On-board acoustic classification found about 40% of the clips that post-retrieval analysis found (Lesmeister 2026, p5).
- Known only at the service visit or afterwards:
  - East Antarctic winter gaps of "weeks or even months" (PASSCAL 2016, slide 20);
  - about 1 month lost to a baler failure (slide 26);
  - GPS-platform retrieval of 77-80%, with 8-17% "still may be retrievable" from on-board storage (White 2009, slide 3).
- RUDICS link breaks occur 30-80 times per day (Childs 2014).
- Raising RUDICS from SOH-only to waveform data needs 50% more battery (PASSCAL 2013, slide 5).

**(c) Post-deployment retrieval or re-detection from on-board storage**
- Yes, retrieval of requested windows is documented:
  - GLISN Phase 1: "limited higher sample rate data can be pulled on-demand to capture events of interest" from station media (Childs 2014). PASSCAL lists "single event higher sample rate downloads" as in development (2013, slide 6).
  - Reventador Fetch: the base station commands nodes to send stored 60 s blocks after a network trigger (Werner-Allen 2006, p4).
  - A vendor abstract describes restricting full-resolution retrieval "to specific periods of interest" (Hamilton 2023).
  - None of these sources reports how often windows were requested or what they yielded.
- Remote reconfiguration is documented:
  - firmware and full Q330/B44 reconfiguration over RUDICS (Childs 2014);
  - threshold set-points changed over the WSN (Meyer 2019 EGU abstract);
  - reporting rates changed over SBD (Behar 2014);
  - ASU schedules sent by satellite (Lesmeister 2026).
- Re-running detection on stored raw data at the node after deployment: not found in any source. UNVERIFIED. At Reventador the detection parameters were never changed in the field (p7).
