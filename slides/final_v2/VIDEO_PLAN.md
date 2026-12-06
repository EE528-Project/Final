# FPGA 동작 영상 계획 (S10, 20초)

조교 공지 (12/6): "FPGA에서 작동하는 하드웨어 구현을 보여주는 비디오 (또는 기타 자료)를 포함하는 것이 좋습니다." 필수는 아니지만 권장이라 넣는다. 발표는 8분이므로 영상은 **20초**로 짧게 만들고, 지환님이 S10에서 영상 위에 말한다.

## 1. 영상에 보일 것 (한 장면, 20초)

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

1. **bitstream program:** Vivado Hardware Manager에서 JTAG로 program한다 (SRAM만). **설정 FLASH에는 쓰지 않는다**
2. **firmware 적재:** `python fw/tools/load_hex.py --port <port> fw/isp_fw/build/isp_fw.hex --run` (`hw/README.md` 절차)
3. **demo lookup 실행:** X150과 같은 방법으로 lookup 하나를 보내고, 결과를 큰 글씨로 출력하는 짧은 host script를 쓴다 (`host/exp2/demo_video.py`, 아직 없음). 출력은 다음 순서다: 요청 (station, 시각, page 범위, θ) → board의 event 목록, 읽은 page, 장치 시간 → PC model의 event 목록 → "bit-exact: YES"
4. **녹화 두 개를 동시에 한다:**
   - 화면 녹화 (OBS Studio 등)
   - 휴대폰으로 board 촬영 (LED, 케이블이 보이게)
5. **편집:**
   - 좌우로 붙인다
   - 20초로 자른다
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
| 12/8까지 | demo script 작성, fake device로 출력 확인 |
| 12/10까지 | board에서 촬영 |
| 12/11까지 | 편집, S10에 넣기, 정지 장면 3장 |
| 12/12–15 | 영상 전환을 포함한 전체 연습 (7:30 목표) |
