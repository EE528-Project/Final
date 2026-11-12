/* Re-creation of the 151_library ascii.c helpers used by PRJ02 */
#include "ascii.h"
#include "uart.h"

int8_t *read_token(int8_t *b, uint32_t n, int8_t *ds)
{
    for (uint32_t i = 0; i < n; i++) {
        int8_t ch = uread_int8();
        for (uint32_t j = 0; ds[j] != '\0'; j++) {
            if (ch == ds[j]) {
                b[i] = '\0';
                return b;
            }
        }
        b[i] = ch;
    }
    b[n - 1] = '\0';
    return b;
}

uint32_t ascii_hex_to_uint32(const int8_t *s)
{
    uint32_t x = 0;
    for (uint32_t i = 0; i < 8 && s[i] != '\0'; i++) {
        int8_t c = s[i];
        uint32_t d;
        if (c >= '0' && c <= '9')      d = c - '0';
        else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
        else break;
        x = (x << 4) | d;
    }
    return x;
}

int8_t *uint32_to_ascii_hex(uint32_t x, int8_t *buffer, uint32_t n)
{
    static const char hex[] = "0123456789abcdef";
    (void)n;   /* callers always pass >= 9 */
    for (int i = 7; i >= 0; i--) {
        buffer[i] = hex[x & 0xF];
        x >>= 4;
    }
    buffer[8] = '\0';
    return buffer;
}
