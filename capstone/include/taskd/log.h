#ifndef TASKD_LOG_H
#define TASKD_LOG_H
#include <stdio.h>
enum taskd_log_level { TASKD_LOG_DEBUG, TASKD_LOG_INFO, TASKD_LOG_WARN, TASKD_LOG_ERROR };
/* Caller owns stream/message. <=4096 bytes, one sanitized line, stream-locked.
 * 0 success or -1 with errno; not async-signal-safe, never call from a handler. */
int taskd_log(FILE *stream, enum taskd_log_level level, const char *message);
#endif
