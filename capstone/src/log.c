#include "taskd/log.h"
#include <errno.h>
#include <string.h>

int taskd_log(FILE *stream, enum taskd_log_level level, const char *message)
{
    if (stream == NULL || message == NULL || level < TASKD_LOG_DEBUG || level > TASKD_LOG_ERROR) {
        errno = EINVAL;
        return -1;
    }
    size_t length = strnlen(message, 4097);
    if (length > 4096) { errno = EOVERFLOW; return -1; }
    char clean[4097];
    for (size_t index = 0; index < length; index++) {
        unsigned char byte = (unsigned char)message[index];
        clean[index] = byte < 32 || byte == 127 ? '.' : (char)byte;
    }
    clean[length] = '\0';
    static const char *const names[] = { "DEBUG", "INFO", "WARN", "ERROR" };
    flockfile(stream);
    int result = fprintf(stream, "[%s] %s\n", names[level], clean);
    int flushed = fflush(stream);
    funlockfile(stream);
    return result < 0 || flushed == EOF ? -1 : 0;
}
