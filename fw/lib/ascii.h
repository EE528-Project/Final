#ifndef ASCII_H_
#define ASCII_H_
#include "types.h"
int8_t  *read_token(int8_t *b, uint32_t n, int8_t *ds);
uint32_t ascii_hex_to_uint32(const int8_t *s);
int8_t  *uint32_to_ascii_hex(uint32_t x, int8_t *buffer, uint32_t n);
#endif
