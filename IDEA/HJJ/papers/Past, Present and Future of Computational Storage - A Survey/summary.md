# Past, Present and Future of Computational Storage: A Survey

> **한 줄 요약:** 연산을 storage로 옮기는 아이디어는 오래됐지만, programming model과 ecosystem 문제로 아직 널리 보급되지 못했다.
>
> **우리에게:** 용어 정리와 분야 지도. 발표에서 "이거 옛날 아이디어 아니야?" 같은 질문에 대비하는 자료. 선택.

- C. Lukken, A. Trivedi, arXiv:2112.09691, 2021
- PDF: `2021_arXiv_ComputationalStorageSurvey.pdf` (32쪽)

## 핵심 근거

- p.21 Table 5: 2011–2021년 flash 기반 연구 23건 중 실제 배포된 것은 2건뿐.

## 읽을 곳 (약 40분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.9–11 §4, Fig. 2–3 | 10분 | SNIA 표준 용어 (CSD, CSP, CSE 등) |
| 2 | p.13–14 §5.2 | 7분 | Active Disk가 실패한 이유 (host CPU가 빨라지고 link가 넓어짐). **발표 질문 대비 자료** |
| 3 | p.20–23 | 15분 | 분류 체계. 우리는 "Fixed function, Embedded CSEE"에 해당 |
| 4 | p.24 §8.4 | 5분 | 남은 과제 |

- **건너뛸 곳:** §3 문헌 수집 방법, §6 distributed file system, §9.2, §10–11

## 우리 프로젝트에 가져올 것

- 분석적 performance model이 부족하다는 지적은 우리 model의 의미를 뒷받침한다.
- p.17에서 RISC-V와 open FPGA를 연구 촉진 요인으로 꼽았다. 우리 platform 선택의 근거.
- "Active Disk가 실패한 이유"는 우리 Figure 2(link가 빨라지면 ISP가 진다)와 같은 이야기다.

## 더 볼 만한 논문 (이 survey가 인용, 다운로드 안 함)

- Cho et al., "Active Disk Meets Flash: A Case for Intelligent SSDs", ICS 2013
- Salamat et al., "NASCENT", FPGA 2021: SmartSSD(FPGA)에서 sorting 가속. 수업 D08 sorter와 연결
- Barbalace & Do, "Computational Storage: Where Are We Today?", CIDR 2021
