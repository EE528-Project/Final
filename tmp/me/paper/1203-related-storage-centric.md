# 1203 — Related work: storage-centric / archival sensor network, detection-over-satellite

목적: IoT-J reviewer가 "TSAR/PRESTO 같은 storage-centric sensor network나, Iridium으로 detection을 보내는 glider/buoy와 무엇이 다른가?"라고 물을 때의 답. `main_iotj.tex`의 Related Work에 아직 cite하지 않은 후보를 PDF 원문으로 확인했다.

PDF 위치: `tmp/me/paper/refs/systems/` (아래 경로는 repo root 기준). text 추출은 `pdftotext`로만 했다. 쪽 번호는 인쇄된 쪽 번호이고, 인쇄된 번호가 없으면 "PDF p.N"으로 적었다.

비교 기준 (우리 system): node가 raw record를 flash에 보관한다 → query 시점에 고른 configuration θ (filter, detector, time constant, threshold, start policy)로 recursive trigger (running-mean normalizer, recursive STA/LTA)를 log 위에서 다시 돌린다 → event list (event당 8 B)만 short-burst-data link share 안에서 보낸다. page마다 recursion을 다시 시작해서 (page-local 또는 fixed-start warm-up) 한 page의 답이 어느 query에서나 같다 (S5).

각 논문마다 아래 세 가지를 적었다: (a) 무엇을 하는가, (b) deployment·write 시점에 고정되는 것과 query 시점에 고르는 것, (c) 저장된 raw data 위에서 detection이나 recursive processing을 다시 돌리는가.

---

## 1. PRESTO (Li, Ganesan, Shenoy, NSDI 2006)

- Citation: M. Li, D. Ganesan, and P. Shenoy, "PRESTO: Feedback-driven data management in sensor networks," NSDI 2006, pp. 311–324.
- PDF: `tmp/me/paper/refs/systems/Li2006_PRESTO_NSDI.pdf` (전문 읽음). 같은 그룹의 HotOS 2005 position paper는 `Desnoyers2005_PRESTO_HotOS.pdf` (이전에 받아 둔 것)
- (a) 2-tier 구조 (proxy + mote). proxy가 ARIMA model을 만들어 parameter를 sensor에 보낸다. sensor는 model 예측에서 벗어난 sample만 push하고, 모든 sample을 flash에 `(t, X_t, X̂_t, e_t)` tuple로 기록한다. historical query는 proxy cache (예측값 + push/pull된 값)로 답하고, 정밀도가 모자라면 sensor archive에서 raw 값을 pull한다.
- (b) write 시점: push 여부 (model과 threshold로 결정). model parameter는 proxy가 online으로 갱신하지만, 바뀐 model은 그 뒤에 sample된 data에만 적용된다. query 시점: 시간 범위와 정밀도 (error tolerance)만 고른다.
- (c) 아니다. archive에 대한 query는 index lookup 후 read하고 그대로 transmit한다. archive 위에서 detector를 다시 돌리지 않는다.
- Quotes:
  - p. 313: "This cached data is used to respond to historical queries so long as query precision is not violated, otherwise the corresponding data is pulled from the local archive at the sensors."
  - p. 317: "A pull request from a proxy involves the use of this index to locate the requested data in the archive, followed by a read and a transmit."
- 우리와의 차이: PRESTO의 archival query는 저장된 sample (또는 proxy의 예측값)을 돌려주고, anomaly 판정은 write 시점의 model-driven push로 끝난다. 우리는 query마다 새로 고른 θ로 trigger를 log 위에서 다시 돌리고 event list만 보낸다.

## 2. Capsule (Mathur et al., SenSys 2006) — journal version으로 읽음

- Citation (읽은 판): G. Mathur, P. Desnoyers, P. Chukiu, D. Ganesan, and P. Shenoy, "Ultra-low power data storage for sensor networks," *ACM Trans. Sensor Netw.*, vol. 5, no. 4, art. 33, 2009. 앞쪽 주석에 "Preliminary versions of this work appear in proceedings of ... SenSys 2006"이라고 적혀 있다. SenSys 2006 원판 PDF는 open source에서 찾지 못했다.
- PDF: `tmp/me/paper/refs/systems/Mathur2009_Capsule_TOSN.pdf` (31쪽 preprint. 인쇄된 쪽 번호가 없어서 PDF 쪽으로 적음)
- (a) NAND flash용 log-structured object store. stream, index, queue, stack, array, file object를 제공하고, object state의 checkpoint와 rollback을 지원한다. flash를 RAM의 backing store로 써서 큰 FFT 같은 signal processing을 돌리는 use case도 든다.
- (b) storage abstraction이라서 query semantics가 없다. index (time, value, event)는 write 시점에 만든다.
- (c) 아니다. stored data 위에서의 processing은 "application이 할 수 있다"는 수준에 그치고, query-time detection이나 그 state 문제는 다루지 않는다. checkpoint는 fault tolerance를 위한 object state 저장이고, 정해지지 않은 θ를 위한 detector state를 저장하는 것은 아니다.
- Quotes:
  - PDF p. 8: "many data-centric applications and research efforts need the capability to perform in-network archival storage, indexing and querying of stored data."
  - PDF p. 6: "it provides energy-efficient support for checkpointing the state of storage objects and the ability to rollback to a previous checkpoint in case of a software fault or a crash."
- 우리와의 차이: Capsule은 log를 저장하고 꺼내는 substrate이다. 그 위에서 query마다 다른 recursive trigger를 돌릴 때 page 답이 query와 무관해야 한다는 문제는 다루지 않는다. 우리 flash log 계층으로 쓸 수 있는, 보완 관계의 system이다.

## 3. TinyDB (Madden et al., TODS 2005)

- Citation: S. R. Madden, M. J. Franklin, J. M. Hellerstein, and W. Hong, "TinyDB: An acquisitional query processing system for sensor networks," *ACM Trans. Database Syst.*, vol. 30, no. 1, pp. 122–173, 2005.
- PDF: `tmp/me/paper/refs/systems/Madden2005_TinyDB.pdf` (52쪽, 전문)
- (a) declarative SQL-like query를 mote network에 보내서, 언제·얼마나 자주 sample할지 (acquisitional)를 query가 정한다. storage point (materialization point)는 최근 data를 담는 작은 buffer이다. event-based query (`ON EVENT`)는 node에 compile되어 들어간 event가 발생하면 시작된다.
- (b) query 시점: sampling period, predicate, aggregate. 하지만 query는 query가 등록된 뒤에 acquire되는 data에 적용된다. event detector는 deployment 시점에 firmware에 compile된다.
- (c) 아니다. 장기 raw archive가 없다 (storage point는 SIZE 8 같은 작은 window).
- Quotes:
  - p. 129: "records in this table are materialized (i.e., acquired) only as needed to satisfy the query, and are usually stored only for a short period of time or delivered directly out of the network."
  - p. 133: "... (in which case the code that generates the event must have been compiled into the sensor node)."
- 우리와의 차이: TinyDB의 query는 앞으로 acquire할 data를 정하고, event 정의는 node에 compile되어 고정된다. 우리 query는 이미 기록된 과거 log에 새로 고른 trigger를 적용한다.

## 4. Lance (Werner-Allen, Dawson-Haggerty, Welsh, SenSys 2008) — PDF 미확보

- Citation: G. Werner-Allen, S. Dawson-Haggerty, and M. Welsh, "Lance: Optimizing high-resolution signal collection in wireless sensor networks," SenSys 2008, pp. 169–182. DOI 10.1145/1460412.1460430.
- PDF: **확보하지 못함.** author page (Harvard)는 404, ACM DL은 403이다. OpenAlex와 Semantic Scholar는 "closed"로 표시한다. scispace/typeset 사본은 HTML만 돌려주었다. 따라서 아래는 **abstract (OpenAlex에서 복원)만 근거로** 적는다.
- Abstract에서 확인되는 것: node가 base station에 전달할 수 있는 양보다 많이 acquire하고, raw signal이 필요해서 in-network aggregation을 쓸 수 없다. Lance는 "how to maximize the overall value of the collected data, subject to resource constraints" 문제를 풀며, resource allocation mechanism과 application-specific policy를 분리한다. Tungurahua 화산의 8-node seismic/acoustic network에서 data collection을 구동했다.
- Quote (abstract): "the system is capable of acquiring more data than can be delivered to the base station, due to severe limits on radio bandwidth and energy."
- 우리와의 차이 (abstract 범위 안에서만): Lance는 bandwidth 제약 아래에서 어떤 raw signal을 가져올지 고른다. 우리는 raw를 보내지 않고, query 시점의 trigger로 log를 다시 처리해서 event list만 보낸다. Lance가 node에서 summary를 어떻게 만드는지 (write 시점에 고정되는지)는 본문을 읽지 못해서 판단하지 않는다.

## 5. Baumgartner et al., DMON/LFDCS (moored buoy 2019, Slocum glider 2020)

요청 범위는 "2013–2019, JASA/MEPS"였다. 2013 JASA glider 논문 (Baumgartner et al., "Real-time reporting of baleen whale passive acoustic detections from ocean gliders," JASA 134(3), 2013)의 open PDF는 core.ac.uk에서 Cloudflare challenge 때문에 받지 못했다. 대신 같은 system (DMON/LFDCS)을 기술하고 평가한 open-access 논문 두 편을 읽었다.

### 5a. Moored buoy (MEE 2019)

- Citation: M. F. Baumgartner *et al.*, "Persistent near real-time passive acoustic monitoring for baleen whales from a moored buoy: System description and evaluation," *Methods Ecol. Evol.*, vol. 10, no. 9, pp. 1476–1489, 2019.
- PDF: `tmp/me/paper/refs/systems/Baumgartner2019_Buoy_MEE.pdf` (NOAA repository 사본)
- (a) 해저 DMON (TMS320C55 DSP, 32 GB flash)이 LFDCS (spectrogram → pitch track → call library와 비교해 classify)를 real time으로 돌린다. pitch track을 Iridium으로 보내면, 육상 analyst가 15-min tally period 단위로 판정한다. audio는 flash에 archive하고 (50 % duty cycle) 회수 뒤에 쓴다.
- (b) deployment 시점: LFDCS와 call library, 8 kB/h 전송 상한. 상한은 "configurable"이다. query 시점: 없다. 육상에서 고를 수 있는 것은 이미 전송된 pitch track에 대한 사람의 판정뿐이다.
- (c) 아니다. archive된 audio는 회수 뒤 평가용 ground truth로만 쓴다. LFDCS는 원래 archived audio용으로 만들었다가 DMON의 real-time 처리로 port된 것이다 (on-board에서 archive를 다시 처리하는 방향은 아니다).
- Quotes:
  - p. 1478: "Detailed detection data are sent to the platform computer in real-time and include pitch tracks and associated classification information, but only up to a maximum of 8 kilobytes of detection data per hour." 같은 쪽: "These recordings were accessible upon recovery of the mooring and used to evaluate the accuracy of near real-time detections."
  - p. 1482: "For right whales, the most common reason (67% of missed detections) was because upcalls occurred after the 8-kilobyte per hour limit was reached and before the end of the 15-min tally period." (Table 3, p. 1483: 다른 종은 19.0–38.8 %)

### 5b. Slocum glider (Front. Mar. Sci. 2020)

- Citation: M. F. Baumgartner *et al.*, "Slocum gliders provide accurate near real-time estimates of baleen whale presence from human-reviewed passive acoustic detection information," *Front. Mar. Sci.*, vol. 7, art. 100, 2020.
- PDF: `tmp/me/paper/refs/systems/Baumgartner2020_Glider_FMARS.pdf` (publisher OA)
- (a)(b)(c) buoy와 같은 DMON/LFDCS이고 같은 8 kB/h 상한을 둔다. Iridium session은 2시간마다 열린다. glider는 session에서 "new mission parameters and waypoints"를 받을 수 있다 (p. 3). 하지만 저장된 audio를 새 parameter로 다시 처리한다는 기술은 없고, 연속 audio는 회수 뒤 download해서 평가에 쓴다 (p. 5).
- Quotes:
  - p. 2: "they are much less useful for mitigation applications because the audio recordings are not accessible to determine species presence until after recovery of the vehicle."
  - p. 3: "the amount of pitch track data sent each hour was limited to 8 kilobytes (kB) to constrain the cost of sending the data and the time and cost of reviewing those data back on shore."
- 우리와의 차이 (5a, 5b 공통): link share가 binding이라는 우리 S2 전제를 독립적으로 보여 주는 사례이다 (buoy의 right whale에서 missed detection의 2/3가 hourly cap 때문). detector는 deployment 전에 고정되고 archive는 회수 뒤에만 쓰인다. 즉 Introduction에서 MERMAID에 대해 적은 구조와 같다. 우리는 그 archive를 node에서, query 시점의 trigger로 다시 돌린다.

## 6. 추가로 찾은, 더 가까운 prior work

### 6a. VoxNet (Allen et al., IPSN 2008) — **가장 가까운 prior work**

- Citation: M. Allen, L. Girod, R. Newton, S. Madden, D. T. Blumstein, and D. Estrin, "VoxNet: An interactive, rapidly-deployable acoustic monitoring platform," IPSN 2008, pp. 371–382.
- PDF: `tmp/me/paper/refs/systems/Allen2008_VoxNet.pdf` (UCLA lab 사본. 인쇄된 쪽 번호가 없어서 PDF 쪽으로 적음. PDF p.1 = p. 371)
- (a) 4-channel microphone array node (PXA255, 802.11 mesh)로 marmot alarm call을 detect하고 localize한다. WaveScript program을 실행 중에 설치할 수 있고, "spill to disk" operator가 raw stream을 node flash에 저장한다. 같은 program을 live data에도 stored data에도 돌릴 수 있다.
- (b) query (program) 시점: detector를 포함한 program 전체를 고른다. write 시점: raw 저장 여부 (spill to disk operator를 붙이는지)만 정한다.
- (c) **mechanism으로는 그렇다.** node-local에 저장된 raw data에 distributed WaveScript program이 접근할 수 있고, 새 detection algorithm을 시험하거나 최근 data를 replay·re-analyze하는 것이 동기로 적혀 있다. 하지만 (i) 배치 뒤 archive된 raw에 program을 다시 돌리는 장소는 server로 기술되어 있고, (ii) node에서 stored data에 detector를 다시 돌린 평가는 없다. (iii) link 예산 (답의 크기 상한), recursive detector의 state가 시작 위치에 따라 달라지는 문제, query와 무관한 page 답 (S5)은 다루지 않는다. 802.11로 연결된 단기 배치 (telemetry-poor 아님)이다.
- Quotes:
  - PDF p. 4 (p. 374): "it will always be important in the testing phases of any new algorithm, as well as for interactive use to replay and re-analyze recent data. ... In a VoxNet deployment, network limitations mean that raw data can only be saved in a node's local storage (and as such can still be accessed by a distributed WaveScript program). After the deployment, stored raw data can be dumped to a large server for archival purposes; the same programs that run in a deployment can be run against the archived raw data."
  - p. 371 (abstract): "an interactive usage model based on run-time installable programs, with the ability to run the same high level program seamlessly over live or stored data."
- 우리와의 차이: VoxNet은 "새 program을 node에 저장된 raw에 돌린다"는 능력을 이미 제공한다. 따라서 우리 novelty를 "re-run 자체"로 주장하면 안 된다. 우리 기여는 다음 세 가지이다. (1) telemetry-poor link share 안에서 event list만 돌려주는 service로 정의하고, fixed trigger 대비 recall을 측정한 것 (0.84–0.93 vs 0.34–0.36). (2) recursive trigger의 page 답이 query의 시작 위치에 따라 달라진다는 문제와, 그것을 없애는 start rule (page-local, fixed-start warm-up) 및 그 조건. (3) read-path 구현.

### 6b. WaveScope position paper (Girod et al., CIDR 2007)

- Citation: L. Girod, Y. Mei, R. Newton, S. Rost, A. Thiagarajan, H. Balakrishnan, and S. Madden, "The case for a signal-oriented data stream management system," CIDR 2007, pp. 397–406.
- PDF: `tmp/me/paper/refs/systems/Girod2007_SignalDSMS_CIDR.pdf`
- (a)(b)(c) signal 지향 stream system을 제안하는 position paper이다 (구현과 평가 없음). marmot query는 acoustic array가 기록한 historical data에서 time window를 뽑아 beamforming을 한다. `DiskArchive`/`DiskSource` operator로 stored data를 query하겠다는 "plan"을 적는다. recursion state나 page consistency 문제는 없다.
- Quotes:
  - p. 398: "... is implemented by first extracting these time windows of interest from the historical data recorded at a multi-channel acoustic array; this is labeled 'Temporal Selection'."
  - p. 403: "many WaveScope applications will need to query a pre-existing stored database, or historical data archived on secondary storage (e.g., disk or flash memory)."
- 우리와의 차이: stored signal에 query하는 것을 동기로만 제시한다. VoxNet이 그 구현이므로, 둘 중 하나만 cite한다면 VoxNet을 cite한다.

### 6c. Multi-resolution storage / DIMENSIONS (Ganesan et al., SenSys 2003)

- Citation: D. Ganesan, B. Greenstein, D. Perelyubskiy, D. Estrin, and J. Heidemann, "An evaluation of multi-resolution storage for sensor networks," SenSys 2003, pp. 89–102.
- PDF: `tmp/me/paper/refs/systems/Ganesan2003_MultiResStorage.pdf` (인쇄된 쪽 번호 없음. PDF p.1 = p. 89)
- (a) node에서 wavelet summary를 여러 해상도로 만들고, 시간이 지나면 summary를 단계적으로 버린다 (aging). query는 coarse summary에서 시작해 drill-down한다.
- (b) write 시점: summary의 종류 (wavelet), epoch, aging. query 시점: drill-down할 영역. raw는 가장 먼저 버린다.
- (c) 아니다. "관심 feature를 미리 모른다"는 동기는 우리와 같지만, 해법이 write-time summary이다. 우리 Introduction의 "θ-independent sketch는 어떤 statistics가 존재할지를 write 시점에 고정한다"는 문장의 대표 prior work이다.
- Quotes:
  - PDF p. 1 (p. 89): "Previous sensor network research has, therefore, focused on in network aggregation and query processing, but has done so for applications where the features of interest are known a priori."
  - PDF p. 3 (p. 91), Fig. 2 caption: "Raw data (lossless) is aged fastest".

---

## 판정 요약

- 우리가 주장하는 것 전체 (telemetry-poor node가 flash log 위에서 query-time θ로 recursive trigger를 다시 돌려 link share 안의 event list를 돌려주고, page 답이 query와 무관하도록 recursion start를 정함)를 이미 하는 논문은 **찾지 못했다.**
- 가장 가까운 것은 **VoxNet**이다. node에 저장된 raw에 새 program (detector)을 돌릴 수 있는 mechanism을 제공한다. 따라서 Related Work의 기존 문장 "None re-runs a trigger with a new configuration over the stored record."는 telemetry-poor platform 문단 안에서는 맞지만, sensor-network 전체로 일반화하면 VoxNet에 의해 반박된다. VoxNet을 cite하고, 차이를 "link-bounded event list, recursive state의 query 독립성, telemetry-poor 평가"로 적어야 한다.
- PRESTO, TinyDB, Capsule, multi-resolution storage는 query가 (i) 저장된 sample이나 write-time summary를 돌려주거나, (ii) 앞으로 acquire할 data에 적용된다. 어느 쪽도 detection을 저장된 raw 위에서 다시 돌리지 않는다.
- Baumgartner DMON/LFDCS는 "detection over satellite"의 대표 사례이다. detector와 8 kB/h 상한이 deployment 시점에 고정되고 audio는 회수 뒤에만 쓰인다. 상한 때문에 놓친 call이 right whale missed detection의 67 %라는 수치는 우리 S2 (link가 binding) 동기를 독립적으로 뒷받침한다.
- Lance는 PDF를 확보하지 못해서 abstract 범위 안에서만 비교했다.

---

## 제안 문단 (Related Work, 기존 첫 두 문단 사이 또는 "Sensor storage" 문단 앞)

```latex
\emph{Archival sensor networks and detection over satellite links.} PRESTO archives every sample in sensor flash and answers historical queries from a proxy cache, pulling the stored values from the sensor when the cache is not precise enough~\cite{presto}; Capsule provides flash objects for such archives~\cite{capsule}, multi-resolution storage keeps wavelet summaries computed at write time and discards raw data first~\cite{dimensions}, and TinyDB queries apply to samples acquired after the query is issued, with event detectors compiled into the node~\cite{tinydb}. Lance chooses which stored high-resolution signals a bandwidth-limited network delivers~\cite{lance}. VoxNet can run a newly installed program over raw audio saved in a node's flash, motivated by re-analysing recent data with new detectors~\cite{voxnet}; it does not bound the answer to a link share or address that a recursive detector's answer for a block of data then depends on where the program starts reading. Moored buoys and gliders that report baleen-whale detections over Iridium run a detector configured before deployment, cap detection data at 8\,kB per hour and use the archived audio only after recovery; on one buoy, two thirds of the missed right-whale periods were calls that came after the hourly cap~\cite{baumgartner2019,baumgartner2020}.
```

(5문장. "None re-runs ..." 문장은 이제 telemetry-poor 문단에만 남기는 것이 안전하다. 필요하면 sensor-network 쪽은 위 VoxNet 문장으로 대체한다.)

---

## `\bibitem` (IEEE style)

```latex
\bibitem{presto} M.~Li, D.~Ganesan, and P.~Shenoy, ``PRESTO: Feedback-driven data management in sensor networks,'' in \emph{Proc. USENIX NSDI}, 2006, pp.~311--324.
\bibitem{capsule} G.~Mathur, P.~Desnoyers, P.~Chukiu, D.~Ganesan, and P.~Shenoy, ``Ultra-low power data storage for sensor networks,'' \emph{ACM Trans. Sensor Netw.}, vol.~5, no.~4, art.~33, 2009. (Preliminary version: G.~Mathur, P.~Desnoyers, D.~Ganesan, and P.~Shenoy, ``Capsule: An energy-optimized object storage system for memory-constrained sensor devices,'' in \emph{Proc. ACM SenSys}, 2006.)
\bibitem{tinydb} S.~R.~Madden, M.~J.~Franklin, J.~M.~Hellerstein, and W.~Hong, ``TinyDB: An acquisitional query processing system for sensor networks,'' \emph{ACM Trans. Database Syst.}, vol.~30, no.~1, pp.~122--173, 2005.
\bibitem{lance} G.~Werner-Allen, S.~Dawson-Haggerty, and M.~Welsh, ``Lance: Optimizing high-resolution signal collection in wireless sensor networks,'' in \emph{Proc. ACM SenSys}, 2008, pp.~169--182.
\bibitem{voxnet} M.~Allen, L.~Girod, R.~Newton, S.~Madden, D.~T.~Blumstein, and D.~Estrin, ``VoxNet: An interactive, rapidly-deployable acoustic monitoring platform,'' in \emph{Proc. ACM/IEEE IPSN}, 2008, pp.~371--382.
\bibitem{dimensions} D.~Ganesan, B.~Greenstein, D.~Perelyubskiy, D.~Estrin, and J.~Heidemann, ``An evaluation of multi-resolution storage for sensor networks,'' in \emph{Proc. ACM SenSys}, 2003, pp.~89--102.
\bibitem{baumgartner2019} M.~F.~Baumgartner \emph{et~al.}, ``Persistent near real-time passive acoustic monitoring for baleen whales from a moored buoy: System description and evaluation,'' \emph{Methods Ecol. Evol.}, vol.~10, no.~9, pp.~1476--1489, 2019.
\bibitem{baumgartner2020} M.~F.~Baumgartner \emph{et~al.}, ``Slocum gliders provide accurate near real-time estimates of baleen whale presence from human-reviewed passive acoustic detection information,'' \emph{Front. Mar. Sci.}, vol.~7, art.~100, 2020.
\bibitem{wavescope} L.~Girod, Y.~Mei, R.~Newton, S.~Rost, A.~Thiagarajan, H.~Balakrishnan, and S.~Madden, ``The case for a signal-oriented data stream management system,'' in \emph{Proc. CIDR}, 2007, pp.~397--406.
```

주의:
- `capsule` 항목의 괄호 부분은 메모이다. bibitem에는 하나만 남긴다. 읽은 것은 TOSN 판이므로 TOSN을 권한다.
- `wavescope`는 제안 문단에서 쓰지 않는다 (VoxNet으로 충분). 필요할 때만 넣는다.
- TOSN의 vol/no/art 번호는 PDF preprint에 "Vol. 0, No. 0"으로 찍혀 있어서 확인하지 못했다. 넣기 전에 ACM DL에서 확인할 것.
