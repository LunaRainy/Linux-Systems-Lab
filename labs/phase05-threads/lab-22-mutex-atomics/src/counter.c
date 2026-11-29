#include "lab22.h"
#include <errno.h>
int lab22_count(enum lab22_mode mode, size_t threads, size_t iterations, uint64_t *out)
{
    (void)mode; (void)threads; (void)iterations; (void)out;
    /* TODO(LAB-22): Implement mutex and C atomic counters with complete joins. */
    errno = ENOSYS; return -1;
}
