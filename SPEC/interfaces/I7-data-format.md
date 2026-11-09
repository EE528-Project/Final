# I7. Data Format

모든 part가 쓰는 data 규약. 계산의 정의는 `02-algorithm.md`.

## 1. Sample

| 항목 | 정의 |
|---|---|
| 형식 | int16, Q1.15 (two's complement) |
| word packing | word = 2 sample. bits[15:0] = x[2m], bits[31:16] = x[2m+1] |
| byte order | little-endian. 그래서 flash byte 배열 = C `int16_t[]` = Python `np.int16` 배열 (`<i2`) |
| page | 4096 byte = 1024 word = 2048 sample. page p는 flash offset p × 4096 |

```
 word m (32 bit)
 +-------------------------------+-------------------------------+
 |  x[2m+1]  (int16)             |  x[2m]  (int16)               |
 +-------------------------------+-------------------------------+
  31                           16 15                             0
```

## 2. Coefficient

| 항목 | 정의 |
|---|---|
| 형식 | int16 Q1.15, 16개, h[0] … h[15] |
| 조건 | Σ\|h[i]\| ≤ 32767 |
| 의미 | y[n] = (Σ h[i]·x[n−i]) >> 15. h[0]이 가장 최근 sample에 곱해진다 |
| 전달 | Host → I1 `SETCOEF` → Firmware → I2 `COEF[i]` |

## 3. Threshold 값

| 이름 | 형식 | 뜻 |
|---|---|---|
| τ (`TAU`) | int32, ≥ 0 | y와 같은 단위 |
| K | uint16, Q8.8, ≥ 1 | K = round_half_up(k · √(π/2) · 256) |
| SUM | uint32 | page의 Σ\|y\| |

## 4. Event record

```
 byte:  0      1      2      3      4      5      6      7
       +------+------+------+------+------+------+------+------+
       |        pos (uint32 LE)    |       peak (int32 LE)     |
       +------+------+------+------+------+------+------+------+
```

- pos: y의 index n (요청 시작 page의 첫 sample = 0). filter 지연 보정 안 함
- peak: 그 위치의 y
