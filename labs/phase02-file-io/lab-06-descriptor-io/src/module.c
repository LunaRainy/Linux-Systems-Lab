#include "lab06.h"
#include <errno.h>

int lab06_transfer(int input_fd,int output_fd,uint64_t byte_limit,struct lab06_transfer_result *out)
{
    (void)input_fd; (void)output_fd; (void)byte_limit; (void)out;
    /* TODO(LAB-06): Implement the documented operation and ownership contract. */
    errno = ENOSYS;
    return -1;
}
