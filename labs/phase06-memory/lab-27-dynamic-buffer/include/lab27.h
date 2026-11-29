#ifndef LSL_LAB27_H
#define LSL_LAB27_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum { LAB27_ARRAY_MAX=65536,LAB27_BUFFER_MAX=1048576 };
/* Caller owns this plan and keeps it alive as long as any borrowing container.
 * calls counts malloc/realloc attempts; fail_at is one-based, 0 disables. Not
 * thread-safe. Do not change plan/container fields directly after init. */
struct lab27_alloc_plan { size_t calls,fail_at; };
struct lab27_array { int64_t *data; size_t size,capacity; struct lab27_alloc_plan *plan; };
struct lab27_buffer { unsigned char *data; size_t size,capacity; struct lab27_alloc_plan *plan; };
/* Containers own data; plan is optional borrowed. Init succeeds empty without
 * allocation. Every non-void operation: 0 success, -1/errno failure. ENOMEM or
 * overflow preserves existing container/data. Elements restricted to +/-1e9;
 * first array growth=4, then double up to max, resize growth zero-fills and
 * shrink keeps capacity. Never realloc(p,0). */
int lab27_array_init(struct lab27_array *array,struct lab27_alloc_plan *plan);
int lab27_array_append(struct lab27_array *array,int64_t value);
int lab27_array_resize(struct lab27_array *array,size_t size);
int lab27_array_set(struct lab27_array *array,size_t index,int64_t value);
int lab27_array_get(const struct lab27_array *array,size_t index,int64_t *out);
int lab27_array_pop(struct lab27_array *array,int64_t *out);
/* Consume data/reset; caller-owned container and plan remain valid. */
void lab27_array_destroy(struct lab27_array *array);
/* Binary buffer, no implicit NUL terminator. Input is borrowed only for call and
 * must not overlap owned buffer. Capacity <=1MiB, checked size addition; zero
 * append accepts NULL. Pointers borrowed from data invalidate on growth/destroy. */
int lab27_buffer_init(struct lab27_buffer *buffer,struct lab27_alloc_plan *plan);
int lab27_buffer_reserve(struct lab27_buffer *buffer,size_t capacity);
int lab27_buffer_append(struct lab27_buffer *buffer,const void *input,size_t length);
void lab27_buffer_destroy(struct lab27_buffer *buffer);

#endif
