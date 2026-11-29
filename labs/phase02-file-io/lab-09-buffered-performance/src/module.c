#include "lab09.h"
#include <errno.h>

int lab09_measure(enum lab09_mode mode,const char *path,size_t buffer_size,struct lab09_measurement *out)
{
    (void)mode; (void)path; (void)buffer_size; (void)out;
    /* TODO(LAB-09): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
