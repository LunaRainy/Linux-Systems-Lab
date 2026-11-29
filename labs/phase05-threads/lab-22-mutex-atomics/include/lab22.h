#ifndef LSL_LAB22_H
#define LSL_LAB22_H
#include <stddef.h>
#include <stdint.h>
enum lab22_mode { LAB22_MUTEX, LAB22_ATOMIC };
/* Borrow out. Valid threads 1..32, iterations 0..1000000, product <=8000000.
 * Return 0 with exact total after all joins; -1/errno, preserve out on error. */
int lab22_count(enum lab22_mode mode, size_t threads, size_t iterations, uint64_t *out);
#endif
