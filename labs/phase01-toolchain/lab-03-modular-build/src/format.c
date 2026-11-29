#include "format.h"
#include <errno.h>
int lab03_format(char *buffer, size_t capacity, int32_t value)
{
    (void)buffer; (void)capacity; (void)value;
    /* TODO(LAB-03): Format without truncation or out-of-bounds writes. */
    errno = ENOSYS;
    return -1;
}
