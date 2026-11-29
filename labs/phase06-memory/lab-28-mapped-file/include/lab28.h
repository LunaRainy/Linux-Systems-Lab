#ifndef LSL_LAB28_H
#define LSL_LAB28_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum lab28_mode { LAB28_READ_ONLY,LAB28_PRIVATE_WRITE,LAB28_SHARED_WRITE };
struct lab28_window { void *base; size_t mapped_length,data_offset,data_length; enum lab28_mode mode; };
/* Borrow fd and out (initially {0}). Validate interval within file, align mmap
 * offset down to page boundary, map at most requested length + one page.
 * length <=1MiB; length 0 creates no mapping. Success transfers mapping only,
 * never fd ownership; caller may close fd after success. -1/errno leaves out
 * empty. Shared write requires writable fd. Concurrent truncation can SIGBUS. */
int lab28_map_window(int fd,uint64_t offset,size_t length,enum lab28_mode mode,struct lab28_window *out);
/* Only SHARED_WRITE, MS_SYNC; -1/errno on failure, no power-loss guarantee. */
int lab28_sync(const struct lab28_window *window);
/* Consume mapping/reset on success; -1/errno leaves descriptor for diagnosis.
 * Borrowed interior pointers become invalid. Does not close the original fd. */
int lab28_unmap(struct lab28_window *window);

#endif
