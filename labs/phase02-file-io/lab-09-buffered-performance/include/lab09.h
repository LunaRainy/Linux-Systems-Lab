#ifndef LSL_LAB09_H
#define LSL_LAB09_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum lab09_mode { LAB09_SYS,LAB09_STDIO,LAB09_PREAD };
struct lab09_measurement { uint64_t bytes,checksum,calls,wall_ns,cpu_ns,rss_kib; };
/* Borrow path/out. Own and close input fd/FILE and bounded buffer. Valid buffer
 * 1..1048576. Return 0 with real measurements; -1/errno preserves out.
 * calls counts data API calls incl EOF, not kernel reads hidden in stdio.
 * checksum is unsigned-byte sum mod 2^64; wall=MONOTONIC, cpu=PROCESS_CPUTIME_ID,
 * rss=Linux getrusage peak KiB (not this operation's allocation delta). */
int lab09_measure(enum lab09_mode mode,const char *path,size_t buffer_size,struct lab09_measurement *out);

#endif
