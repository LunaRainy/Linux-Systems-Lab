#ifndef LSL_LAB35_H
#define LSL_LAB35_H
#include <stddef.h>
#include <stdint.h>
enum lab35_mode { LAB35_REFUSED, LAB35_HALF_CLOSE, LAB35_RESET, LAB35_BACKPRESSURE };
/* Probe owns and reaps its own bounded processes. Caller owns any result buffer. */
int lab35_probe(enum lab35_mode mode, char *json_output, size_t capacity);

#endif
