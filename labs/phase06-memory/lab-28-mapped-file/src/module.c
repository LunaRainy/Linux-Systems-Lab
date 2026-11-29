#include "lab28.h"
#include <errno.h>

int lab28_map_window(int fd,uint64_t offset,size_t length,enum lab28_mode mode,struct lab28_window *out)
{
    (void)fd; (void)offset; (void)length; (void)mode; (void)out;
    /* TODO(LAB-28): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab28_sync(const struct lab28_window *window)
{
    (void)window;
    /* TODO(LAB-28): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab28_unmap(struct lab28_window *window)
{
    (void)window;
    /* TODO(LAB-28): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
