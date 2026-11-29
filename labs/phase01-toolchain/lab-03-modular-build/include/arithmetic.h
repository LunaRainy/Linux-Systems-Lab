#ifndef LSL_ARITHMETIC_H
#define LSL_ARITHMETIC_H
#include <stdint.h>
enum lab03_operation { LAB03_ADD, LAB03_SUB };
/* Borrow out, write result on success (0). Invalid operation/input: -1/EINVAL.
 * Inputs must be in the range specified in parse.h; output is unchanged on error. */
int lab03_eval(enum lab03_operation op, int32_t left, int32_t right, int32_t *out);
#endif
