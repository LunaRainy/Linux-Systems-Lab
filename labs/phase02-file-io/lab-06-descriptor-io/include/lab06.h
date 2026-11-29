#ifndef LSL_LAB06_H
#define LSL_LAB06_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stdint.h>
struct lab06_transfer_result { uint64_t bytes_read, bytes_written; };
/* Borrow distinct input/output fd; never close them. Read in blocks <=16384.
 * Stop at EOF or byte_limit (UINT64_MAX means to EOF); zero limit performs no I/O.
 * Return 0 and write out; -1/errno preserves out. Already emitted bytes cannot
 * be rolled back on failure. Retry read/write EINTR and maintain short-write
 * progress; propagate other errors. Invalid fd/out: -1/EINVAL or syscall errno. */
int lab06_transfer(int input_fd,int output_fd,uint64_t byte_limit,struct lab06_transfer_result *out);

#endif
