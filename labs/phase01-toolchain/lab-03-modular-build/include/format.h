#ifndef LSL_FORMAT_H
#define LSL_FORMAT_H
#include <stddef.h>
#include <stdint.h>
/* Caller owns buffer. Write signed decimal plus newline plus NUL.
 * Return byte length excluding NUL; -1/EINVAL for invalid pointer,
 * -1/ENOSPC for insufficient capacity. Never write beyond capacity. */
int lab03_format(char *buffer, size_t capacity, int32_t value);
#endif
