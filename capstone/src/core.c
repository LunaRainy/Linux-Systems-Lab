#include "taskd/core.h"
#include <errno.h>

int taskd_protocol_feed(struct taskd_protocol *parser, const unsigned char *data, size_t length)
{
    (void)parser; (void)data; (void)length;
    /* TODO(LAB-47): Implement bounded incremental framing and validation. */
    errno = ENOSYS; return -1;
}
int taskd_pool_submit(struct taskd_pool *pool, struct taskd_task *task)
{
    (void)pool; (void)task;
    /* TODO(LAB-48): Implement bounded submission and ownership transfer. */
    errno = ENOSYS; return -1;
}
int taskd_pool_close(struct taskd_pool *pool, unsigned grace_ms)
{
    (void)pool; (void)grace_ms;
    /* TODO(LAB-48): Implement cooperative shutdown and join every worker. */
    errno = ENOSYS; return -1;
}
int taskd_execute(const struct taskd_task *task, struct taskd_result *result)
{
    (void)task; (void)result;
    /* TODO(LAB-48): Implement supported operations, timing and owned results. */
    errno = ENOSYS; return -1;
}
int taskd_run(const struct taskd_config *config, const char *test_control_path)
{
    (void)config; (void)test_control_path;
    /* TODO(LAB-49): Implement loopback epoll service and complete lifecycle. */
    errno = ENOSYS; return -1;
}
