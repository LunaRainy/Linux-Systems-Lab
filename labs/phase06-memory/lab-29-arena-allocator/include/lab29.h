#ifndef LSL_LAB29_H
#define LSL_LAB29_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum { LAB29_ALIGNMENT=16,LAB29_HEADER_BYTES=32,LAB29_MAX_LIVE=128 };
typedef struct lab29_arena lab29_arena;
struct lab29_allocation { uint64_t id; size_t offset,requested_bytes; };
struct lab29_statistics { size_t live_blocks,requested_bytes,arena_bytes; };
/* Owned control object plus one independent 16-aligned region. Bytes 4096..1MiB,
 * multiple of16. NULL/errno failure. Internal free-list/block layout is learner
 * work. Never use a separate libc allocation for each user request. */
lab29_arena *lab29_create(size_t bytes);
/* First fit; positive unique ID, <=128 live; requested bytes >0 and <=arena-32.
 * Split only if remainder fits 32-byte header+16-byte payload. Return 0 with
 * arena-relative aligned offset; -1/errno preserves out and arena on failure.
 * ENOMEM=space shortage (CLI continues); EINVAL/EEXIST=invalid/duplicate ID. */
int lab29_allocate(lab29_arena *arena,uint64_t id,size_t bytes,struct lab29_allocation *out);
/* Free exact live ID, coalesce physically adjacent free blocks; -1/ENOENT if
 * unknown. No pointer outside region may be inspected or freed. */
int lab29_release(lab29_arena *arena,uint64_t id);
/* Operate on requested payload bytes only, not alignment slack/block headers. */
int lab29_fill(lab29_arena *arena,uint64_t id,unsigned char value);
int lab29_checksum(const lab29_arena *arena,uint64_t id,uint64_t *out);
int lab29_stats(const lab29_arena *arena,struct lab29_statistics *out);
/* Consume all region/control storage; NULL allowed. No external handle remains. */
void lab29_destroy(lab29_arena *arena);

#endif
