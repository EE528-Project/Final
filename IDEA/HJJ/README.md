# HJJ 아이디어 후보: SSD 안에서 Signal Detection 하기

> **상태:** 팀 주제는 아직 정하지 않았다. 각자 조사한 아이디어를 가져와 비교하기로 했고, 이 폴더는 그중 **HJJ 후보**다.

> **아이디어:** SSD 안에 작은 detection accelerator를 넣어서, 센서 데이터 전체가 아니라 찾은 event만 host로 보낸다. SSD가 없으니 Arty-A7 FPGA 위에 "작은 SSD"를 직접 만든다.
>
> **Punchline:** "계산을 빠르게 한 것이 아니라, 데이터를 덜 옮겨서 이겼다."
>
> **Contribution:** detection threshold 하나가 accuracy와 speedup을 함께 정한다. 이 trade-off를 수식으로 미리 예측하고 FPGA에서 측정해 확인한다. prior work 10편 중 이것을 한 연구는 없다.

---

## 무엇을 읽으면 되나

| 순서 | 파일 | 내용 | 시간 |
|---|---|---|---|
| 1 | 이 README | 아이디어 세 줄, 읽는 순서 | 2분 |
| 2 | [proposal/proposal.md](proposal/proposal.md) | **아이디어 전체.** 쉬운 비유, problem, punchline까지의 논증, FPGA로 SSD를 만드는 방법, 수식, 수업 개념 적용, prior work와 다른 점, 상용화 현황과 HBF, 예상 질문 | 20분 |
| 3 | [plan/plan.md](plan/plan.md) | **선정될 경우의 계획.** 3단계 scope, 만들 block, evaluation, 일정, 역할, risk | 10분 |
| 4 | [plan/learning.md](plan/learning.md) | **이 프로젝트로 배우는 것.** storage, SoC, accelerator, signal processing, performance modeling | 5분 |
| 5 | [papers/README.md](papers/README.md) | **논문 10편과 이 아이디어의 관계를 한 장으로.** 어느 논문이 어느 부분과 관련되고 무엇이 다른지 | 5분 |
| 6 | `papers/<논문 제목>/summary.md` | 논문별 한 줄 요약, 볼 page, 가져올 것 | 필요할 때 |

**시간이 없으면:** proposal.md의 맨 위 요약과 1절(비유), 3절(논증 표)만 읽어도 된다.

---

## 다른 후보와 비교할 때

| 기준 | 이 아이디어 |
|---|---|
| Punchline | 하나로 분명하다: "데이터를 덜 옮겨서 이겼다". demo(23초 vs 1초)로 바로 보인다 |
| Novelty | ISP 자체는 오래된 아이디어다. 새로운 것은 "threshold가 accuracy와 speedup을 함께 정한다"는 한 점뿐이다 |
| 수업 연결 | P3(Sorter + DMA + UART)가 뼈대. AHB slave, register, accelerator, DMA를 모두 쓴다 |
| 구현 부담 | 새로 만들 것: flash emulator, detection accelerator, firmware command, host script. 최소 목표는 P3 sorter 재사용으로 가능 |
| 산업 흐름 | SSD 안 계산은 상용화가 드물고(SmartSSD는 사실상 단종), 산업은 link를 넓히는 방향(HBF)으로 간다. 약점이지만, 우리 model이 이 흐름을 설명할 수 있어서 발표에서는 강점으로 쓸 수 있다 (proposal 10절) |
| 약점 / risk | signal processing 주제로 인정될지 TA 확인이 필요하다. UART가 실제 SSD link보다 훨씬 느려서 speedup이 과장돼 보일 수 있다(model 외삽으로 대응) |

---

## 폴더 구조

```
HJJ/
├── README.md              ← 지금 이 파일
├── proposal/
│   └── proposal.md        아이디어와 제안 전체
├── plan/
│   ├── plan.md            무엇을, 언제, 누가 만드는가
│   └── learning.md        이 프로젝트로 배우는 것
└── papers/
    ├── README.md          이 아이디어와 각 논문의 관계 (한눈에 보기)
    └── <논문 제목>/
        ├── summary.md     한 줄 요약, 읽을 곳, 우리와의 관계
        └── *.pdf          논문 원문
```

---

## 논문 목록

아이디어를 판단하는 데는 **필수** 3편(약 2시간)이면 충분하다. 나머지는 이 주제가 선정되면 역할에 따라 읽는다. 각 논문이 이 아이디어의 어느 부분과 관련되는지는 [papers/README.md](papers/README.md)에 표로 정리했다.

| 논문 | 한 줄 요약 | 우리에게 주는 것 | 누가 |
|---|---|---|---|
| [Active Storage (VLDB 1998)](papers/Active%20Storage%20for%20Large-Scale%20Data%20Mining%20and%20Multimedia/summary.md) | disk 안의 느린 processor라도 filter로 data movement를 줄이면 server를 이긴다 | performance model의 출발점 | **필수** |
| [INSIDER (ATC 2019)](papers/INSIDER%20-%20Designing%20In-Storage%20Computing%20System%20for%20Emerging%20High-Performance%20Drive/summary.md) | FPGA accelerator를 drive data path에 끼우면 interconnect bottleneck을 넘는다 | FPGA ISP 구조, flash emulation 선례 | **필수** |
| [Smart SSD (SIGMOD 2013)](papers/Query%20Processing%20on%20Smart%20SSDs%20-%20Opportunities%20and%20Challenges/summary.md) | 결과가 적은 query는 약한 SSD CPU에서 처리하는 편이 빠르다 | 실제 SSD 구조도, output 크기에 따른 역전 | **필수** |
| [Active Flash (MSST 2012)](papers/Active%20Flash%20-%20Out-of-core%20Data%20Analytics%20on%20Flash%20Storage/summary.md) | SSD controller는 느리지만 signal detection은 output이 90% 이상 줄어 SSD 안에서 돌릴 만하다 | **가장 가까운 prior work.** 차별점 비교 대상 | Theory |
| [Summarizer (MICRO 2017)](papers/Summarizer%20-%20Trading%20Communication%20with%20Computing%20Near%20Storage/summary.md) | 약한 SSD core에 전부 넘기면 느리고, 넘길 비율을 동적으로 정해야 한다 | link bandwidth sweep 실험 형식 | Theory |
| [Biscuit (ISCA 2016)](papers/Biscuit%20-%20A%20Framework%20for%20Near-Data%20Processing%20of%20Big%20Data%20Workloads/summary.md) | 약한 SSD CPU로는 부족하고, flash 옆 HW filter가 있어야 이득이 크다 | "왜 HW accelerator인가"의 근거 | HW |
| [FEMU (FAST 2018)](papers/The%20CASE%20of%20FEMU%20-%20Cheap,%20Accurate,%20Scalable%20and%20Extensible%20Flash%20Emulator/summary.md) | RAM에 latency model만 얹어도 실제 SSD를 꽤 정확히 흉내 낸다 | flash emulator latency parameter | HW |
| [Cosmos+ OpenSSD (TOS 2020)](papers/Cosmos+%20OpenSSD%20-%20Rapid%20Prototype%20for%20Flash%20Storage%20Systems/summary.md) | FPGA 하나에 SSD controller HW와 FTL firmware를 모두 공개한 연구용 SSD | 실제 SSD block 구조, FTL | SW |
| [Active Flash (FAST 2013)](papers/Active%20Flash%20-%20Towards%20Energy-Efficient,%20In-Situ%20Data%20Analytics%20on%20Extreme-Scale%20Machines/summary.md) | simulation output을 SSD에서 바로 분석하면 싸고 energy도 적게 든다 | 실제 SSD firmware에 ISP command를 넣은 방법 | SW |
| [Computational Storage Survey (2021)](papers/Past,%20Present%20and%20Future%20of%20Computational%20Storage%20-%20A%20Survey/summary.md) | 오래된 아이디어지만 ecosystem 문제로 아직 널리 보급되지 못했다 | 용어, 발표 질문 대비 | 선택 |
