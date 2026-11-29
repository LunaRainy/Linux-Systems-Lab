#include "lab29.h"
#include <errno.h>

lab29_arena * lab29_create(size_t bytes)
{
    (void)bytes;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return NULL;
}

int lab29_allocate(lab29_arena *arena,uint64_t id,size_t bytes,struct lab29_allocation *out)
{
    (void)arena; (void)id; (void)bytes; (void)out;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab29_release(lab29_arena *arena,uint64_t id)
{
    (void)arena; (void)id;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab29_fill(lab29_arena *arena,uint64_t id,unsigned char value)
{
    (void)arena; (void)id; (void)value;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab29_checksum(const lab29_arena *arena,uint64_t id,uint64_t *out)
{
    (void)arena; (void)id; (void)out;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab29_stats(const lab29_arena *arena,struct lab29_statistics *out)
{
    (void)arena; (void)out;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

void lab29_destroy(lab29_arena *arena)
{
    (void)arena;
    /* TODO(LAB-29): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    /* No resource was created by the untouched stub. */
}
