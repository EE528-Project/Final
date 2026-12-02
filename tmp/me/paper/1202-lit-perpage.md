# 1202 문헌 조사: per-block (per-page / per-clip / per-file / per-chunk) normalization은 실제로 쓰이는가

목적: Sensors J reviewer 지적 "page-level normalization은 straw man이다, 인용된 어떤 시스템도 page마다 normalization을 다시 시작하지 않는다"에 답할 근거를 찾는다.
질문: 실제 발표된 detector나 배포된 recorder가 adaptive statistics를 **block 자신의 통계로 시작하는지 (이전 data에서 넘어온 state 없이)**, 아니면 **state를 이어받는지 (carried)**.

## 규칙과 표기

- PDF 위치: `tmp/me/paper/refs/perpage/` (15개). 새로 받은 것 6개 (arXiv, EURASIP, Frontiers, MDPI). 나머지 9개는 이미 `refs/signal`, `refs/birdvox`, `refs/systems`에 있던 같은 PDF를 복사했다
- 코드와 문서 snapshot: `tmp/me/paper/refs/perpage/code_snapshots/` (BirdVoxDetect, librosa, ObsPy의 source와 doc을 text로 저장. PDF가 아니므로 "논문 본문"과 구분해 표시한다)
- 쪽 번호: 학술지 인쇄 쪽이 PDF에 찍혀 있으면 그 번호 (예: p. 41), 없으면 PDF 쪽 (예: PDF p. 4)을 쓴다
- verdict 세 종류:
  - **supports**: per-block normalization (또는 initialization)이 실제로 쓰인다
  - **stateful**: state를 이어받는 (carried) normalization
  - **not relevant**
- 원칙: 본문 (또는 코드)에 그렇게 쓰여 있지 않으면 per-block이라고 하지 않았다. 본문이 initialization을 말하지 않으면 "명시 없음"이라고 적었다

---

## A. Bioacoustics: PCEN과 BirdVox

### A1. Lostanlen et al., "Per-Channel Energy Normalization: Why and How" (IEEE SPL 2019)

- 인용: V. Lostanlen, J. Salamon, M. Cartwright, B. McFee, A. Farnsworth, S. Kelling, J. P. Bello, "Per-Channel Energy Normalization: Why and How," *IEEE Signal Processing Letters*, vol. 26, no. 1, pp. 39–43, Jan. 2019. DOI: 10.1109/LSP.2018.2878620 (NYU author copy)
- 파일: `Lostanlen2019_PCENWhyHow.pdf`
- 인용문:
  - p. 41: "The original implementation of PCEN [14] defines φT(t) as a first-order IIR filter whose response to E(t, f) is M(t, f) = (E ∗ φT)(t, f) = sE(t, f) + (1 − s)M(t − τ, f), (2) where 0 < s < 1 is the weight of the associated autoregressive process (AR(1)) and τ is the discretization time step ("hop size") in seconds."
  - p. 41: "Filtering each subband f in E(t, f) with φT aims at estimating the intensity of background noise at f while remaining invariant to the intensity of foreground events."
  - p. 40 (Fig. 1 caption): "Mel-frequency spectrogram and PCEN computed with default librosa 0.6.1 parameters and T = 60 ms (see Section IV)."
  - p. 40: 통계 분석에 쓴 data는 "66 ten-second recordings" (SONYC), "100 half-minute recordings" (DCASE 2013), "15 one-minute recordings" (BirdVox)이다
- 해석: PCEN은 AR(1) recursion이므로 state M(t−τ, f)를 이어받는다. 그런데 **M의 초기값과, recording 사이에 state를 이어가는지는 본문에 없다.** 분석 data가 서로 다른 10 s–1 min recording들이므로 recording마다 따로 계산했을 가능성이 높지만, 본문이 그렇게 말하지는 않는다. Fig. 1은 librosa 0.6.1 기본값을 썼다고 하는데, 0.6.1의 `pcen`은 `scipy.signal.lfilter(...)`를 `zi` 없이 호출한다 (A5 참고). 따라서 그 그림은 호출마다 state 0에서 시작한다. 이것은 코드에서 확인한 사실이고, 논문 본문에는 없다
- verdict: **stateful** (정의는 carried recursion이고, initialization은 명시 없음)

### A2. Lostanlen et al., "Robust sound event detection in bioacoustic sensor networks" (PLoS ONE 2019)

- 인용: V. Lostanlen, J. Salamon, A. Farnsworth, S. Kelling, J. P. Bello, "Robust sound event detection in bioacoustic sensor networks," *PLoS ONE*, 14(10): e0214168, 2019. DOI: 10.1371/journal.pone.0214168
- 파일: `Lostanlen2019_RobustSED.pdf` (PLoS 출판본)
- 인용문:
  - p. 9: "the input to the system is an acoustic scene of arbitrarily long duration. ... For every t, we compute y(t) by sliding a window of duration equal to 150 ms and hop size equal to 50 ms over the time-frequency representation E(t, f) of the acoustic scene."
  - p. 14: "we apply PCEN according to Eq 7 with ε = 10−6; α = 0.8; δ = 10; r = 1/4; and TPCEN = 60 ms"
  - p. 10: "we design auxiliary features as nine long-term order statistics (median, quartiles, deciles, percentiles, and permille) summarizing the power spectral density in E(t, f) over windows of duration TCA. ... a preliminary experiment revealed that all values above five minutes led to a background estimator of sufficiently low variance to avoid overfitting. We set TCA to 30 minutes"
  - p. 25: "PCEN relies on the assumption that background noise is stationary at a short time scale (TPCEN = 60ms), of the order of the duration of the acoustic events of interest; whereas CA computes auxiliary features at a longer temporal scale (TCA = 30 m)."
  - p. 7 (BAD challenge 비판): "because these acoustic scenes are presented to the competitors under the forms of ten-second audio segments, rather than continuous recordings of several hours, the development and evaluation of some context-adaptive machine listening methods, such as the ones relying on spectrotemporal summary statistics for modeling background noise, remain out of the scope of practical applicability."
  - p. 6: "we combine all our findings into a deep learning system for avian flight call detection in continuous recordings. This system is named BirdVoxDetect ... released under the MIT free software license."
- 해석: PCEN (60 ms)도, context adaptation (30 min order statistics)도 연속 recording 위의 시간 축 통계이다. PCEN의 초기값과 chunk 경계 처리는 본문에 없다. p. 7은 반대 방향으로 쓸 수 있다. **10 s clip 단위로 나눠 주는 benchmark에서는 긴 context를 쓰는 방법을 평가할 수 없다**고 저자들이 직접 말한다. 즉 clip 단위 처리가 이 분야의 흔한 평가 형식이라는 증거이다
- verdict: **stateful** (long-term context를 이어받는 방향을 주장. p. 7은 clip 단위 data 형식이 흔하다는 간접 근거)

### A3. Lostanlen et al., "BirdVox: Machine listening for bird migration monitoring" (bioRxiv 2022)

- 인용: V. Lostanlen, A. Cramer, J. Salamon, A. Farnsworth, B. M. Van Doren, S. Kelling, J. P. Bello, "BirdVox: Machine listening for bird migration monitoring," bioRxiv 2022.05.31.494155, 2022. DOI: 10.1101/2022.05.31.494155 (CC-BY 4.0)
- 파일: `Lostanlen2022_BirdVoxMachineListening.pdf`
- 인용문:
  - PDF p. 7: "we construct φT as a first-order IIR filter whose response to E is of the form M(t, f) = sE(t, f) + (1 − s)M(t − τ, f), ... τ = 1.5 ms is the hop size ... The recursive implementation above is more computationally efficient than FFT-based convolution while having a smaller memory footprint." / "we set T = 60 ms"
  - PDF p. 8: "We compute the running median of the PCEN-gram over non-overlapping windows of duration 30 minutes, for each mel-frequency subband f independently. ... We call "sensor fault features" the resulting time–frequency representation"
  - PDF p. 6: "The single-board computer streams this sequence under the form of 20-second buffers, which are progressively appended to a lossless audio file in FLAC format."
- 해석: PCEN은 recursion (carried)이고 초기값은 명시가 없다. 30 min median은 겹치지 않는 window마다 **그 window만의 통계**로 계산한다 (block-local). 다만 이 값은 sensor fault 검출 feature이고, detector normalization이 아니다
- verdict: **stateful** (PCEN). 30 min non-overlapping median은 block-local 통계이지만 normalization 용도가 아니므로 reviewer 답변의 근거로는 약하다

### A4. BirdVoxDetect 공개 코드 (A2가 release한 detector) — code-level 근거

- 인용: BirdVox, *birdvoxdetect* (MIT license), `birdvoxdetect/core.py`, commit dbc4284 (2021-07-12). https://github.com/BirdVox/birdvoxdetect/blob/dbc428485d638f129dba49eb9b41fe242bf11696/birdvoxdetect/core.py
- 파일: `code_snapshots/birdvoxdetect_core_py_dbc4284.txt` (PDF 아님)
- 코드 인용 (해당 줄 번호):
  - l. 62: 기본 detector `detector_name="birdvoxdetect-v03_trial-12_network_epoch-068"` (이름에 "T-"가 없으므로 context 없는 model)
  - l. 197–204: `has_context = "T-" in detector_name` / `if has_context: queue_length = 4 ... else: chunk_duration = 450; queue_length = 1`
  - l. 319–327: `for chunk_id in range(...): chunk_start = chunk_id * chunk_length; sound_file.seek(chunk_start); chunk_audio = sound_file.read(chunk_length + chunk_padding); # Compute PCEN. chunk_pcen = compute_pcen(chunk_audio, sr)`
  - l. 1273–1281: `compute_pcen`이 `librosa.pcen(melspec, sr=..., hop_length=..., gain=..., bias=..., power=..., time_constant=...)`를 호출한다. **`zi`를 넘기지 않는다**
  - l. 1417: `"pcen_time_constant": 0.06`
  - l. 311–312 주석: "Define padding. Set to one second ... Any value above clip duration (150 ms) would work." padding은 chunk **뒤쪽**에만 붙는다 (`read(chunk_length + chunk_padding)`)
  - context model일 때 (l. 588–592): 최근 4개 chunk를 이어 붙여 percentile을 계산한다 (`np.concatenate(deque ...)`, `np.percentile(...)`). 이 context는 chunk를 넘어 이어진다
- 해석: 배포용 BirdVoxDetect는 긴 recording을 450 s chunk로 나누고, **chunk마다 PCEN을 새로 계산한다.** PCEN filter state는 이전 chunk에서 넘어오지 않고 library 기본값으로 다시 시작한다. 이 사실은 코드에만 있고 논문 본문에는 없다. PCEN 시간 상수 (60 ms)가 chunk (450 s)보다 훨씬 짧아서 restart transient는 무시할 만하다. 저자들도 그래서 이렇게 구현했다고 볼 수 있지만, 그 이유는 코드에 적혀 있지 않다
- verdict: **supports** (code-level. 배포 detector가 adaptive normalizer를 chunk마다 다시 초기화한다)

### A5. librosa `pcen` 문서와 코드 — reference 구현의 기본 동작

- 인용: B. McFee et al., *librosa* 0.10.2, `librosa.pcen` documentation. https://librosa.org/doc/0.10.2/generated/librosa.pcen.html ; streaming 예제: https://librosa.org/doc/0.10.2/auto_examples/plot_pcen_stream.html ; 코드: librosa 0.6.1 / 0.10.2 `librosa/core/spectrum.py`
- 파일: `code_snapshots/librosa_0.10.2_pcen_doc.html.txt`, `librosa_0.10.2_plot_pcen_stream.html.txt`, `librosa_0.6.1_core_spectrum_py.txt`, `librosa_0.10.2_core_spectrum_py.txt` (PDF 아님)
- 인용:
  - doc: "zi : np.ndarray — The initial filter delay values. This may be the zf (final delay values) of a previous call to pcen, or computed by scipy.signal.lfilter_zi." / "return_zf : bool — If True, return the final filter delay values along with the PCEN output P. This is primarily useful in streaming contexts, where the final state of one block of processing should be used to initialize the next block. If False (default) only the PCEN values P are returned."
  - streaming 예제 주석: "# Initialize the PCEN filter delays to steady state / zi = None" 뒤에 "# store the final delays for use as zi in the next iteration / P, zi = librosa.pcen(..., zi=zi, return_zf=True)"
  - 0.10.2 코드 l. 2604–2608: `if zi is None: ... zi[:] = scipy.signal.lfilter_zi([b], [1, b - 1])[:]` (data와 무관한 고정 초기 state)
  - 0.6.1 코드 l. 1483: `S_smooth = scipy.signal.lfilter([b], [1, b - 1], ref, axis=axis)` (`zi` 없음, 즉 zero initial state)
- 해석: PCEN reference 구현은 **기본값으로 호출마다 state를 새로 시작한다.** block 사이에 state를 이으려면 사용자가 `zi`/`return_zf`를 직접 넘겨야 한다. 문서도 이것을 "streaming contexts"의 선택 사항으로 설명한다. 따라서 block 단위로 `pcen`을 호출하는 pipeline (A4, B1)은 자동으로 per-block initialization이 된다
- verdict: **supports** (software 기본 동작. 논문 근거가 아니므로 footnote나 software citation으로만 쓴다)

### A6. Wang et al., "Trainable Frontend For Robust and Far-Field Keyword Spotting" (ICASSP 2017, 원래 PCEN)

- 인용: Y. Wang, P. Getreuer, T. Hughes, R. F. Lyon, R. A. Saurous, "Trainable frontend for robust and far-field keyword spotting," *Proc. IEEE ICASSP*, 2017, pp. 5670–5674. DOI: 10.1109/ICASSP.2017.7953242. arXiv:1607.05666
- 파일: `Wang2017_PCEN.pdf` (arXiv v1)
- 인용문:
  - PDF p. 1: "Although techniques such as mean–variance normalization [6] and cepstral mean normalization [7] can be used to alleviate this issue to some extent, it is nontrivial to deal with time-varying loudness in an online fashion."
  - PDF p. 2: "M(t, f) = (1 − s)M(t − 1, f) + sE(t, f), (2) where s is the smoothing coefficient." / "this operation is causal and is done for each channel independently, making it suitable for real-time implementation. The AGC emphasizes changes relative to recent spectral history"
- 해석: PCEN은 causal이고 state를 이어받는 online normalizer로 설계되었다. 초기값은 명시가 없다. 저자들은 PCEN을 utterance 단위 mean–variance / cepstral mean normalization과 대비한다. 이 대비는 speech에서 segment 단위 normalization이 표준 관행이었다는 간접 근거이다 (단, 인용된 [6], [7] 원문은 이번에 읽지 않았다)
- verdict: **stateful**

### A7. Stowell et al., "Automatic acoustic detection of birds through deep learning: the first Bird Audio Detection challenge" (Methods Ecol. Evol. 2019)

- 인용: D. Stowell, M. D. Wood, H. Pamuła, Y. Stylianou, H. Glotin, "Automatic acoustic detection of birds through deep learning: the first Bird Audio Detection challenge," *Methods in Ecology and Evolution*, 10(3):368–380, 2019. DOI: 10.1111/2041-210X.13103. arXiv:1807.05812
- 파일: `Stowell2019_BirdAudioDetection.pdf` (arXiv v1. 쪽 번호는 preprint 쪽)
- 인용문:
  - PDF p. 3: "This was that audio should be divided into ten-second clips, and the task specification would be to label each clip with a binary label indicating the presence or absence of birds."
  - PDF p. 5: "All sound files used in the public challenge were normalised in amplitude and saved as 16-bit single-channel PCM at 44.1 kHz sampling rate" / footnote 1: "Normalisation via the sox tool using gain -n -2."
  - PDF p. 5 (Chernobyl data): "The selected recordings were then split into 1 s clips."
- 해석: 공개 benchmark 자체가 file (clip)마다 따로 amplitude normalization되어 있다 (`sox gain -n`은 각 file의 peak로 정규화). detection 단위도 10 s (또는 1 s) clip이다. 단, adaptive detector의 state를 말하는 것은 아니고 data 준비 단계의 정적 per-file 정규화이다
- verdict: **supports** (per-file 정규화와 per-clip detection이 표준 benchmark 형식이다)

### A8. Grill & Schlüter, "Two Convolutional Neural Networks for Bird Detection in Audio Signals" (EUSIPCO 2017, BAD challenge 1위)

- 인용: T. Grill, J. Schlüter, "Two convolutional neural networks for bird detection in audio signals," *Proc. 25th EUSIPCO*, Kos, Greece, 2017, pp. 1764–1768 (Crossref 기준). DOI: 10.23919/EUSIPCO.2017.8081512. PDF: https://new.eurasip.org/Proceedings/Eusipco/Eusipco2017/papers/1570347092.pdf
- 파일: `Grill2017_BirdDetectionCNN.pdf` (EURASIP PDF에는 1814–1818이 찍혀 있어 Crossref의 1764–1768과 다르다. 아래 쪽 번호는 PDF에 찍힌 번호이고, manuscript에서는 Crossref 쪽을 쓴다)
- 인용문:
  - p. 1815: "For each audio file under analysis, we first compute an STFT magnitude spectrogram ... and scale magnitudes logarithmically. The features are normalized per frequency band to zero mean and unit variance. This is implemented using a batch normalization step [4] prior to the first network layer ... Finally, for the bulbul submission, from each spectrogram we subtract its mean over time, as a simple way of removing frequency-dependent (colored) noise."
  - p. 1815: "This highest-scoring submission to the challenge uses a network with a wide receptive field of 1000 frames (14 s)"
  - p. 1814: "Most of the files are 10 seconds long, but there are exceptions with a duration of up to 22 seconds or down to only one second."
- 해석: 우승 system (bulbul)은 **file마다 그 file 자신의 band별 시간 평균을 빼서** background를 제거한다. 이전 file의 통계는 쓰지 않는다. per-band 표준화는 batch normalization (학습된 전역 통계)이므로 이 부분은 per-file이 아니다
- verdict: **supports** (per-file spectral mean subtraction)

### A9. Allen et al., "A Convolutional Neural Network for Automated Detection of Humpback Whale Song in a Diverse, Long-Term Passive Acoustic Dataset" (Front. Mar. Sci. 2021)

- 인용: A. N. Allen, M. Harvey, L. Harrell, A. Jansen, K. P. Merkens, C. C. Wall, J. Cattiau, E. M. Oleson, "A convolutional neural network for automated detection of humpback whale song in a diverse, long-term passive acoustic dataset," *Frontiers in Marine Science*, 8:607321, 2021. DOI: 10.3389/fmars.2021.607321
- 파일: `Allen2021_HumpbackCNN.pdf` (쪽 번호는 article 쪽 1–12)
- 인용문:
  - p. 2: "Recording files consisted of a sequence of 75 s blocks of audio, hereafter referred to as segments, with start times prescribed by the duty cycle."
  - p. 3: "Per-channel energy normalization first normalizes by componentwise dividing the STFT with a temporally smoothed version of the same STFT and then applies a stabilized root compression. The smoothing is done for each channel (frequency bin) independently ... We used a non-trainable smoothing constant s = 0.04."
  - p. 4: "The input pipeline read entire segments at once and sliced them into context windows. ... PCEN, when used, was applied to the entire segment before the context windows were extracted. This avoids edge effects from the smoothing filter."
  - p. 4: "All metrics were computed at the segment level by averaging (mean pooling) the scores of non-overlapping context windows covering the segment"
  - p. 1 (abstract)와 본문: 13개 site, 14년, 187,000 h 넘는 data에 적용
- 해석: 장기 archive (HARP) 분석 detector가 **PCEN을 75 s segment 단위로 적용한다.** 즉 adaptive normalizer가 segment마다 새로 시작한다. 저자들이 밝힌 이유는 "context window 경계의 edge effect를 피하려고"이다. 이 문장은 input pipeline (학습) 절에 있다. 추론에서도 같은 front end를 썼는지는 명시하지 않았지만, 평가 단위가 segment이다 (p. 4). 시간 상수: s = 0.04이면 약 1/s = 25 frame이다 (내 계산. stride 30 ms면 약 0.75 s). 따라서 75 s segment에 비하면 restart 구간이 짧다
- verdict: **supports** (block = 75 s 녹음 segment 단위 PCEN. reviewer 답변의 가장 직접적인 근거)

### A10. Nolasco et al., "Learning to detect an animal sound from five examples" (Ecol. Inform. 2023)

- 인용: I. Nolasco, S. Singh, V. Morfi, V. Lostanlen, A. Strandburg-Peshkin, E. Vidaña-Vila, L. Gill, H. Pamuła, H. Whitehead, I. Kiskin, F. H. Jensen, J. Morford, M. G. Emmerson, E. Versace, E. Grout, H. Liu, D. Stowell, "Learning to detect an animal sound from five examples," *Ecological Informatics*, 77:102258, 2023. DOI: 10.1016/j.ecoinf.2023.102258. arXiv:2305.13210
- 파일: `Nolasco2023_FewShotBioacoustic.pdf` (arXiv v1 쪽)
- 인용문:
  - PDF p. 18: "Our few-shot template matching method computes cross-correlation across the time axis between each of the events (shots) provided for a file and the rest of the recording. A different detection threshold is set for each audio file based on the max value of the cross-correlation results between the shots provided."
  - PDF p. 19: "The first 5 positive (POS) annotations are used for calculation of positive class prototype and the rest of the audio file is treated as the negative class ... We randomly sample time regions from the negative class to calculate the negative prototype."
  - PDF p. 24: "most systems use Mel spectrograms with PCEN, and standard CNNs."
  - PDF p. 29: "qualitative feedback from expert users indicated that non-stationarity exerted an effect: this was shown by a reduction in performance for time-regions distant from the annotated examples." / "Our design decision to use the first few examples in a dataset is reflective of initialising a system before deploying it in a new recording situation."
- 해석: DCASE few-shot bioacoustic task의 baseline은 threshold와 prototype을 **audio file마다 그 file의 data로 새로 정한다** (file 사이에 state 없음). 동시에 같은 file 안에서도 초기화 지점에서 멀어질수록 성능이 떨어진다 (drift)고 보고한다. 이것은 우리 논문의 "초기 통계가 낡으면 손해"라는 주장과 같은 방향이다
- verdict: **supports** (per-file initialization of detection statistics)

### A11. Prince et al., "Deploying Acoustic Detection Algorithms on Low-Cost, Open-Source Acoustic Sensors for Environmental Monitoring" (Sensors 2019, AudioMoth)

- 인용: P. Prince, A. Hill, E. Piña Covarrubias, P. Doncaster, J. L. Snaddon, A. Rogers, "Deploying acoustic detection algorithms on low-cost, open-source acoustic sensors for environmental monitoring," *Sensors*, 19(3):553, 2019. DOI: 10.3390/s19030553
- 파일: `Prince2019_AudioMothDetection.pdf` (쪽 번호는 "n of 23")
- 인용문:
  - p. 9: "When deployed, the algorithm-equipped devices cycled through sleeping for two seconds, collecting samples for 512 ms and running the analysis for 276 ms."
  - p. 11: "AudioMoth's SRAM is configured to use a single partition of 8192 samples at 48 kHz. This constitutes listening for 171 ms. The 5 s sleep period, combined with the listening period creates a short duty cycle"
  - p. 11: "The ratio between the 14 kHz frequency component and the 8 kHz component of each sample produces an identifier robust to broad spectrum noise." / "The median value for the set of 64 ratios is compared to a threshold. If a cicada call is detected in a partition, a 30 s recording is made. If it is not detected, the device returns to sleep."
  - p. 7: "The threshold was chosen based on the response from recordings of the target species when they produce echolocation calls."
- 해석: 배포된 on-device detector (AudioMoth)는 깨어날 때마다 채운 partition (171–512 ms) **하나만 보고** 판정한다. partition 사이에 넘어가는 detection state는 없다. 다만 threshold는 고정 값이고, adaptive normalization은 partition 안의 band ratio (14 kHz / 8 kHz) 정도이다. 즉 "block마다 독립 판정"의 예이지 "block 통계로 adaptive normalizer를 시작"하는 예는 아니다
- verdict: **supports** (약함. block-local, stateless 판정. adaptive normalization은 아님)

---

## B. Seismology

### B1. Zhu & Beroza, "PhaseNet: A Deep-Neural-Network-Based Seismic Arrival Time Picking Method" (GJI 2019)

- 인용: W. Zhu, G. C. Beroza, "PhaseNet: a deep-neural-network-based seismic arrival-time picking method," *Geophysical Journal International*, 216(1):261–273, 2019. DOI: 10.1093/gji/ggy423. arXiv:1803.03211
- 파일: `Zhu2019_PhaseNet.pdf` (arXiv v1 쪽)
- 인용문:
  - PDF p. 4: "We apply minimal data preprocessing to the training data. We normalize each component waveform by removing its mean and dividing it by the standard deviation (Figure 4(a-c))."
  - PDF p. 15: "PhaseNet predicts the probability distributions of P and S picks for every data point in the time series, so it may be applied to continuous data for earthquake detection."
- 해석: 입력 waveform을 **그 waveform (sample window) 자신의 mean과 std로** 정규화한다. 이전 data의 통계는 쓰지 않는다. 연속 data에 적용할 때 어떤 길이로 잘라 정규화하는지는 본문에 없다
- verdict: **supports** (per-window normalization)

### B2. Perol, Gharbi & Denolle, "Convolutional neural network for earthquake detection and location" (Sci. Adv. 2018, ConvNetQuake)

- 인용: T. Perol, M. Gharbi, M. Denolle, "Convolutional neural network for earthquake detection and location," *Science Advances*, 4(2):e1700578, 2018. DOI: 10.1126/sciadv.1700578. arXiv:1702.02073
- 파일: `Perol2018_ConvNetQuake.pdf` (arXiv v1 쪽)
- 인용문:
  - PDF p. 3: "We divide the continuous waveform data into monthly streams. We normalize each stream individually by subtracting the mean over the month and dividing by the absolute peak amplitude (independently for each of the 3 channels). We extract two types of 10 second long windows from these streams"
  - PDF p. 6: 연속 data 평가는 "one month of continuous waveform data recorded with GS.OK029 in July 2014. The 3-channel waveforms are cut into 10 second long ... windows"
- 해석: 연속 기록을 **월 단위 chunk로 나누고, chunk마다 그 chunk의 통계로 정규화한다** (chunk 사이에 state 없음, chunk 안에서는 non-causal). block이 매우 크다 (1개월)
- verdict: **supports** (per-chunk normalization)

### B3. Trnkoczy, "Understanding and parameter setting of STA/LTA trigger algorithm" (NMSOP-2 IS 8.1)

- 인용: A. Trnkoczy, "Understanding and parameter setting of STA/LTA trigger algorithm," in *New Manual of Seismological Observatory Practice 2 (NMSOP-2)*, Information Sheet 8.1, GFZ Potsdam, 1999, amended 2011/2012. DOI: 10.2312/GFZ.NMSOP-2_IS_8.1
- 파일: `Trnkoczy2012_STALTA_IS8.1.pdf`
- 인용문:
  - PDF p. 2: "It continuously calculates the average values of the absolute amplitude of a seismic signal in two consecutive moving-time windows. ... The long time window (LTA) provides information about the temporal amplitude of seismic noise at the site."
  - PDF p. 3: "The STA/LTA algorithm continuously keeps track of the always-present changes in the seismic noise amplitude at the station site ... Calculations are repeatedly performed in real time."
  - PDF p. 10: "Either the LTA value is continuously updated and calculated during the event as usual, or the LTA value is kept frozen at the moment when channel trigger is declared. ... Most of seismic recorders available in the market have both frozen or continuously updated LTA user-selectable options."
- 해석: 실시간 seismic recorder의 STA/LTA는 연속 stream 위에서 LTA state를 이어받는다. 이 문서는 per-segment restart를 다루지 않는다
- verdict: **stateful**

### B4. Turner, Latto & Reading, "An ObsPy library for event detection and seismic attribute calculation" (2021) + ObsPy STA/LTA 코드

- 인용: R. J. Turner, R. B. Latto, A. M. Reading, "An ObsPy library for event detection and seismic attribute calculation: preparing waveforms for automated analysis," arXiv:2108.08601, 2021 (Journal of Open Research Software 게재본). 코드: ObsPy 1.4.1 `obspy/signal/trigger.py`, https://github.com/obspy/obspy/blob/1.4.1/obspy/signal/trigger.py
- 파일: `Turner2021_ObsPyEventDetection.pdf`, `code_snapshots/obspy_1.4.1_signal_trigger_py.txt`
- 인용문:
  - PDF p. 4: "Waveform data from each seismometer is written into separate files comprising only a single day of data for a single component" / "The get waveforms function recombines downloaded or locally stored files into a single obspy Trace object for the requested time period ... The user should examine small subsets of the time period of interest (e.g. a week at a time) based on factors including data volume and computer hardware performance."
  - PDF p. 4: "We use an adapted version of the obspy coincidence trigger function to create a reference catalogue of events based on the STA/LTA characteristic function at each seismometer"
  - PDF p. 10: "Memory and disk space will limit the volume of data that can be processed in a contiguous chunk"
  - ObsPy 코드 `recursive_sta_lta_py` (l. 91–101): `sta = 0.` / `lta = np.finfo(0.0).tiny  # avoid zero division` / ... / `charfct[:nlta] = 0`. `classic_sta_lta_py` (l. 225–226): `# Pad zeros` / `sta[:nlta - 1] = 0`
- 해석: 표준 library의 STA/LTA는 **입력 array만 보고 state를 0에서 시작하고, 첫 nlta sample의 출력은 버린다** (warm-up). 이전 array의 state를 받는 인자는 없다. Turner et al.은 하루 단위 file을 이어 붙여 사용자가 정한 기간 (예: 1주)을 하나의 Trace로 처리한다. 그래서 그 기간 안에서는 state가 이어지고, 기간 (contiguous chunk)마다 다시 시작한다
- verdict: Turner: **stateful** (chunk 안에서 carried. chunk마다 restart는 암묵적). ObsPy 코드: **supports** (code-level. per-array initialization과 warm-up 버림이 기본)

---

## C. CFAR (radar)

### C1. Rohling, "Radar CFAR Thresholding in Clutter and Multiple Target Situations" (IEEE TAES 1983)

- 인용: H. Rohling, "Radar CFAR thresholding in clutter and multiple target situations," *IEEE Trans. Aerospace and Electronic Systems*, AES-19(4):608–621, Jul. 1983. DOI: 10.1109/TAES.1983.309350
- 파일: `Rohling1983_RadarCFARThresholding.pdf`
- 인용문:
  - p. 609: "In existing CFAR systems target decision is commonly performed using the sliding window technique. The data available in the reference window enter into an algorithm for the calculation of the decision threshold."
- 해석: CA/OS-CFAR의 threshold는 test cell 주변 reference window (같은 scan의 공간 이웃)에서만 나온다. 시간 축 state를 이어받지 않는다. 그러나 block (page) restart와는 구조가 다르다 (sliding window이다)
- verdict: **not relevant** (유비만 가능)

### C2. Levanon, clutter-map CFAR correspondence (IEEE TAES 1987)

- 인용: N. Levanon, "Numerically efficient calculations of clutter map CFAR performance," *IEEE Trans. Aerospace and Electronic Systems*, AES-23(6):813–814, Nov. 1987. DOI: 10.1109/TAES.1987.310918 (제목과 DOI는 Crossref로 확인)
- 파일: `Levanon1987_ClutterMapCFARCalc.pdf`
- 인용문:
  - p. 813: "Exponential smoothing refers to a recursive background estimate at a given cell, which can be described by p_n = (1 − w)p_{n−1} + w q_n ... where p_n is the present background estimate, p_{n−1} is the previous estimate, q_n is the present input, and w is a weight coefficient."
- 해석: clutter-map CFAR는 cell마다 scan을 넘어 background state를 이어받는다 (우리 논문의 carried reference와 같은 구조)
- verdict: **stateful**

---

## 요약

### 판정 목록

| # | source | verdict |
|---|---|---|
| A1 | Lostanlen 2019 SPL (PCEN why and how) | stateful (init 명시 없음) |
| A2 | Lostanlen 2019 PLoS ONE (robust SED) | stateful (p. 7은 clip 형식이 흔하다는 간접 근거) |
| A3 | Lostanlen 2022 bioRxiv (BirdVox) | stateful (30 min block median은 fault feature 용도) |
| A4 | BirdVoxDetect 코드 (450 s chunk마다 PCEN) | supports (code-level) |
| A5 | librosa `pcen` (기본은 호출마다 init) | supports (software) |
| A6 | Wang 2017 (원래 PCEN) | stateful |
| A7 | Stowell 2019 (BAD challenge) | supports (per-file 정규화, per-clip task) |
| A8 | Grill & Schlüter 2017 (BAD 1위) | supports (per-file spectral mean subtraction) |
| A9 | Allen 2021 (humpback, 187k h) | supports (75 s segment마다 PCEN) |
| A10 | Nolasco 2023 (DCASE few-shot) | supports (per-file threshold/prototype) |
| A11 | Prince 2019 (AudioMoth on-device) | supports (약함: block-local 판정, 고정 threshold) |
| B1 | Zhu & Beroza 2019 (PhaseNet) | supports (per-window normalization) |
| B2 | Perol 2018 (ConvNetQuake) | supports (월 단위 chunk normalization) |
| B3 | Trnkoczy (STA/LTA IS 8.1) | stateful |
| B4 | Turner 2021 / ObsPy 코드 | Turner stateful, ObsPy 코드 supports (per-array init) |
| C1 | Rohling 1983 (CFAR) | not relevant |
| C2 | Levanon 1987 (clutter-map CFAR) | stateful |

### reviewer에 답하는 데 가장 좋은 source (3–4개)

1. **Allen et al. 2021 (A9)**: 장기 archive (187,000 h)를 분석하는 detector가 PCEN (adaptive normalizer)을 75 s 녹음 segment마다 적용한다고 본문에 명시한다 (p. 4). reviewer가 말한 "page마다 normalization을 다시 시작하는 cited system"에 가장 직접 해당한다
2. **BirdVoxDetect (A2 + A4)**: 논문 (PLoS ONE 2019)이 release한 배포 detector가 450 s chunk마다 PCEN을 새로 계산한다. 이 사실은 코드에만 있으므로 software citation과 함께 쓴다
3. **Grill & Schlüter 2017 (A8)** (+ Stowell 2019 (A7)): BAD challenge 1위 system이 file마다 그 file의 spectral mean을 뺀다. benchmark data 자체도 file마다 정규화되어 있다
4. **PhaseNet (B1) / ConvNetQuake (B2)**: seismology에서도 window나 월 단위 chunk를 그 자신의 통계로 정규화한다

### 주의 (정직하게 써야 할 점)

- 위 시스템들의 per-block 처리는 **block에 비해 normalizer 시간 상수가 매우 짧은 경우**이다 (BirdVoxDetect는 60 ms 대 450 s, Allen은 약 25 frame 대 75 s). 그래서 restart 손해가 작다. 우리 논문의 결과 (Ts가 page와 비슷하거나 더 길면 page-local이 손해)는 바로 이 가정이 깨지는 영역을 다룬다. 이것을 오히려 논지로 쓰는 것이 좋다
- 시간 축을 이어받는 쪽 (PCEN 정의 A1/A6, STA/LTA B3, clutter-map CFAR C2)이 streaming의 표준이다. 따라서 우리의 carried baseline도 straw man이 아니다
- A4, A5, B4 (ObsPy)는 논문 본문이 아니라 코드 근거이다. manuscript에서는 software citation (commit 또는 version 명시)으로만 인용한다
- PCEN 논문 (A1, A2, A6) 본문은 PCEN의 초기값이나 chunk 경계 처리를 말하지 않는다. "Lostanlen et al.이 per-clip으로 초기화했다"고 쓰면 안 된다

### manuscript용 문장 제안 (영어, 한 문장)

> Restarting adaptive normalization at block boundaries is not hypothetical: archival detectors apply PCEN to each 75-s recording segment \cite{allen2021humpback}, the released BirdVoxDetect recomputes PCEN independently for every 450-s chunk \cite{lostanlen2019robust,birdvoxdetect_dbc4284}, the winning bird-audio-detection system subtracts each file's own spectral mean \cite{grill2017two}, and seismic pickers normalize each window or monthly stream by its own statistics \cite{zhu2019phasenet,perol2018convnetquake}; these choices are benign when the normalizer time constant is short relative to the block, which is exactly the assumption our page-level analysis relaxes.
