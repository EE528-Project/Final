# FPGA 동작 영상 (S10, 14초, 2배속)

조교 공지 (12/6): "FPGA에서 작동하는 하드웨어 구현을 보여주는 비디오 (또는 기타 자료)를 포함하는 것이 좋습니다." 필수는 아니지만 권장이라 넣는다. 발표는 8분이므로 영상은 **20초**로 짧게 만들고, 지환님이 S10에서 영상 위에 말한다.

## 0. 현재 상태 (12/8)

- **영상 완성:** `media/fpga_demo.mp4` (정진님이 OBS로 녹화 · 편집, 2560×1440, 13.8초, 2배속). 왼쪽 위 board 카메라, 왼쪽 아래 터미널 (`demo_video.py`), 오른쪽 request A/B 그래프 (PC model ○, FPGA board ×, 공유 page 1685), 아래 자막
- **발표 맨 끝에 링크로 튼다 (12/8 결정):** S14 (결론) 아래 '▶ Demo: the board running (14 s video)'가 YouTube 영상으로 가는 링크다. 주소: https://youtu.be/BmwdzA1iSO8 (12/8 정진님 업로드, `spec.py`의 `DEMO_URL`)
- PDF 안 영상 재생 (Screen annotation)은 viewer마다 달라서 (Evince, 브라우저는 재생 안 함) 쓰지 않는다. 링크는 거의 모든 PDF viewer에서 열린다 (12/8 빌드에서 시험 주소로 PDF 링크 확인)
- S10에는 영상 마지막 장면 (`media/fpga_demo_poster.png`, BIT-EXACT YES 화면)을 정지 그림으로 둔다
- **YouTube 올릴 때:** '일부 공개 (unlisted)'를 권한다 (링크를 아는 사람만 본다). 발표는 조교님 컴퓨터에서 PDF로 하고 인터넷이 된다 (12/8 확인). 로컬 mp4는 쓰지 않는다
- **시간:** S10 0:25, S14 0:35 (결론 15초 + YouTube 열기 · 영상 14초). S14 시작이 7:25를 넘으면 영상은 건너뛴다
- 덱은 PDF만 둔다 (12/8). pptx는 빌드 중 임시 폴더에서만 만든다

## 1. 영상에 보일 것 (처음 계획, 12/6)

```
 +------------------------------+---------------------------------------------+
 |  phone video: Arty-A7 board  |  laptop terminal (large font)               |
 |  USB cable, LEDs blinking    |  > lookup: station <sta>, quake at <time>   |
 |  while the lookup runs       |    pages <a>-<b>, theta <detector, k>       |
 |                              |  board -> <n> events, <r> pages read, <t>   |
 |                              |  PC model -> <n> events                     |
 |                              |  bit-exact: YES                             |
 +------------------------------+---------------------------------------------+
   caption (bottom): "Arty-A7 · 50 MHz · request over UART · answer checked against the PC model"
```

- `<...>` 자리는 촬영 때 나온 실제 값이 들어간다. 숫자를 미리 정하거나 고치지 않는다
- 소리는 넣지 않는다 (지환님이 말한다). 자막은 아래 한 줄만 둔다
- 보여줄 메시지는 하나다: **노트북이 lookup을 보내면 board가 답하고, 그 답이 PC model과 bit 단위로 같다** (S10 key 줄과 같은 말)

## 2. 촬영 순서

1. **bitstream program:** Vivado Hardware Manager에서 JTAG로 program한다 (SRAM만). **설정 FLASH에는 쓰지 않는다**. 12/6 현재 board에는 bitstream과 firmware가 올라가 있어 (ping 응답) 1–2를 건너뛰어도 된다. 전원을 껐다 켜면 다시 한다
2. **firmware 적재:** `python fw/tools/load_hex.py --port <port> fw/isp_fw/build/isp_fw.hex --run` (`hw/README.md` 절차)
3. **demo lookup 실행:** `cd host && python3 -P exp2/demo_video.py /dev/ttyUSB1` (12/6 작성, board에서 확인). X150과 같은 방법으로 lookup 하나 (Gorda 2014, GB220, M3.4)를 보내고, 겹치는 두 요청의 답을 PC model과 비교해 큰 글씨로 출력한다. 줄마다 1.2초 쉬어 영상이 따라갈 수 있다. 12/6 board 실행 결과:

   ```
   Record : sea-floor pressure, station GB220 (Gorda, 2014-02-10)
   Quake  : M3.4, P wave at 19:10:11 UTC
   Lookup : pages 1684-1685 (2 pages), running-mean trigger, k = 4.5
   Start  : each page warms up from a fixed page (L = 6, s = 3)
   Laptop -> board : request A
   Board  -> laptop: 9 events, board time 1.4 ms
   Laptop -> board : request B (starts one page later)
   Board  -> laptop: 13 events, board time 1.6 ms
   PC model        : 9 events (A), 13 events (B)
   Pages read (A)  : 10  (query 2 + warm-up 7 + 1)
   BIT-EXACT vs PC model ........ YES
   SAME ANSWER on shared pages .. YES
   ```
4. **녹화 두 개를 동시에 한다:**
   - 화면 녹화 (OBS Studio 등)
   - 휴대폰으로 board 촬영 (LED, 케이블이 보이게)
5. **편집:**
   - 좌우로 붙인다
   - 짧게 자른다 (완성본 13.8초, 2배속)
   - 자막 한 줄을 넣는다
   - mp4 (1080p, H.264)로 내보낸다
6. **넣기:** `slides/final_v2/media/fpga_demo.mp4`. S10 사진 자리에 영상의 첫 장면을 정지 그림으로 둔다

## 3. 발표 때 재생 (PDF 발표의 제약)

발표는 PDF로 한다. PDF 안에 넣은 영상은 viewer에 따라 재생되지 않는 경우가 많다.

| 방법 | 장점 | 위험 |
|---|---|---|
| **A (권장): 우리 노트북에서 발표하고, S10에서 미리 열어 둔 player로 전환** (Alt-Tab) | 확실히 재생된다 | 전환에 2–3초 걸린다. 연습으로 줄인다 |
| B: 조교에게 미리 영상 파일을 보내고 발표 PC에서 재생 | 노트북 연결이 필요 없다 | 발표 PC에 codec이 없을 수 있다 |
| C (예비): S10에 영상의 정지 장면 3장 (요청 → 답 → bit-exact: YES) | 어디서나 보인다 | 움직이는 모습은 없다 |

- **조교에게 물어볼 것:** 우리 노트북을 연결할 수 있는지, 영상을 PDF와 따로 틀어도 되는지
- 어느 방법이든 C의 정지 장면 3장은 backup으로 만들어 둔다

## 4. 일정 (발표 12/16 수)

| 날짜 | 할 일 |
|---|---|
| 12/6 (완료) | demo script 작성, board에서 실행 확인 (bit-exact YES) |
| 12/10까지 | board에서 촬영 |
| 12/11까지 | 편집, S10에 넣기, 정지 장면 3장 |
| 12/12–15 | 영상 전환을 포함한 전체 연습 (7:45 목표, 8분 안) |
