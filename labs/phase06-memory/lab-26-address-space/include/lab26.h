#ifndef LSL_LAB26_H
#define LSL_LAB26_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
struct lab26_mapping { uintptr_t start,end; uint64_t offset; char permissions[5]; char *path; };
struct lab26_maps { struct lab26_mapping *entries; size_t count; };
struct lab26_objects { uintptr_t data,bss,heap,stack,anonymous; size_t page_size; int data_value,bss_value,stack_value; };
/* Capture only /proc/self/maps. Borrow out initialized to {0}; success transfers
 * sorted entries and separately owned path strings. -1/errno leaves it empty.
 * Driver must keep its data/heap/stack/mmap objects alive through capture and
 * serialization. uintptr_t values are observations, not physical addresses or
 * a license to dereference after object lifetime. No local stack pointer escapes. */
int lab26_capture_maps(struct lab26_maps *out);
/* Consume entries/paths and reset; NULL allowed. No sampled object is freed here. */
void lab26_maps_destroy(struct lab26_maps *maps);

#endif
