#ifndef LSL_LAB08_H
#define LSL_LAB08_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum lab08_kind { LAB08_FILE,LAB08_DIRECTORY,LAB08_SYMLINK,LAB08_OTHER };
struct lab08_entry { char *name; enum lab08_kind kind; uint64_t size,blocks; unsigned mode; };
struct lab08_listing { struct lab08_entry *entries; size_t count; };
struct lab08_limits { size_t max_entries,max_depth; };
struct lab08_totals { uint64_t logical_bytes,allocated_bytes,entries; };
/* Borrow directory; out must initially be {0}. On success transfer ownership of
 * entries and every NUL-terminated name to out. Byte-sort UTF-8 names, no . or ..,
 * use lstat semantics. -1/errno leaves out empty and frees all partial results. */
int lab08_list(const char *directory,struct lab08_listing *out);
/* Consume owned result, free names/array and reset to {0}; NULL allowed. */
void lab08_listing_destroy(struct lab08_listing *listing);
/* Borrow path/limits/out. Include root at depth 0; never follow symlinks.
 * 0=success with totals; -1/errno preserves out. EOVERFLOW on sum overflow,
 * E2BIG on entry/depth limit; ownership of all DIR/fd stays inside this call. */
int lab08_du(const char *path,const struct lab08_limits *limits,struct lab08_totals *out);

#endif
