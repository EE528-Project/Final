#ifndef UART_H_
#define UART_H_
#include "types.h"
void   uwrite_int8(int8_t c);
void   uwrite_int8s(const int8_t *s);
int8_t uread_int8(void);
int8_t uread_int8_noecho(void);
#endif
