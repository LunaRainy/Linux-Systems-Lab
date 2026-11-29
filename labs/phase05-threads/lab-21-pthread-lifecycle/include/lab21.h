#ifndef LSL_LAB21_H
#define LSL_LAB21_H
#include <stddef.h>
#include <stdint.h>
enum lab21_mode { LAB21_JOIN, LAB21_DETACH };
struct lab21_options { enum lab21_mode mode; size_t threads; size_t tasks; };
struct lab21_result { size_t submitted, completed, threads, live_threads; uint64_t sum; };
/* Borrow options/out. Own all created thread resources and parameter storage.
 * Return 0 only after workers no longer access storage; -1/errno on failure.
 * Preserve *out on failure. Never return pointers to a terminated thread stack. */
int lab21_run(const struct lab21_options *options, struct lab21_result *out);
#endif
