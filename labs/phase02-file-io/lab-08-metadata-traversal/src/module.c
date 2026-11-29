#include "lab08.h"
#include <errno.h>

int lab08_list(const char *directory,struct lab08_listing *out)
{
    (void)directory; (void)out;
    /* TODO(LAB-08): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

void lab08_listing_destroy(struct lab08_listing *listing)
{
    (void)listing;
    /* TODO(LAB-08): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    /* No resource was created by the untouched stub. */
}

int lab08_du(const char *path,const struct lab08_limits *limits,struct lab08_totals *out)
{
    (void)path; (void)limits; (void)out;
    /* TODO(LAB-08): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
