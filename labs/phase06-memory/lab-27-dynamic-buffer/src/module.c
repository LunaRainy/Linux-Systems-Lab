#include "lab27.h"
#include <errno.h>

int lab27_array_init(struct lab27_array *array,struct lab27_alloc_plan *plan)
{
    (void)array; (void)plan;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_array_append(struct lab27_array *array,int64_t value)
{
    (void)array; (void)value;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_array_resize(struct lab27_array *array,size_t size)
{
    (void)array; (void)size;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_array_set(struct lab27_array *array,size_t index,int64_t value)
{
    (void)array; (void)index; (void)value;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_array_get(const struct lab27_array *array,size_t index,int64_t *out)
{
    (void)array; (void)index; (void)out;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_array_pop(struct lab27_array *array,int64_t *out)
{
    (void)array; (void)out;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

void lab27_array_destroy(struct lab27_array *array)
{
    (void)array;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    /* No resource was created by the untouched stub. */
}

int lab27_buffer_init(struct lab27_buffer *buffer,struct lab27_alloc_plan *plan)
{
    (void)buffer; (void)plan;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_buffer_reserve(struct lab27_buffer *buffer,size_t capacity)
{
    (void)buffer; (void)capacity;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab27_buffer_append(struct lab27_buffer *buffer,const void *input,size_t length)
{
    (void)buffer; (void)input; (void)length;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

void lab27_buffer_destroy(struct lab27_buffer *buffer)
{
    (void)buffer;
    /* TODO(LAB-27): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    /* No resource was created by the untouched stub. */
}
