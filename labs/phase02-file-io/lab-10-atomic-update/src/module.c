#include "lab10.h"
#include <errno.h>

int lab10_update(const char *input,const char *target,lab10_checkpoint hook,void *context,struct lab10_update_result *out)
{
    (void)input; (void)target; (void)hook; (void)context; (void)out;
    /* TODO(LAB-10): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab10_cleanup(const char *directory,size_t *removed)
{
    (void)directory; (void)removed;
    /* TODO(LAB-10): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
