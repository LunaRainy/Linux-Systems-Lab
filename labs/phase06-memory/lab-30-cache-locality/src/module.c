#include "lab30.h"
#include <errno.h>

int lab30_measure_access(enum lab30_access order,size_t elements,size_t repeats,uint32_t seed,struct lab30_result *out)
{
    (void)order; (void)elements; (void)repeats; (void)seed; (void)out;
    /* TODO(LAB-30): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}

int lab30_measure_counters(enum lab30_layout layout,size_t threads,size_t iterations,struct lab30_result *out)
{
    (void)layout; (void)threads; (void)iterations; (void)out;
    /* TODO(LAB-30): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
