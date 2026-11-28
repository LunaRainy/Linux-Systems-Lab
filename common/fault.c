#include "lsl_fault.h"
#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <unistd.h>

static int trigger(lsl_fault *plan, size_t *length) {
    if (plan == NULL || plan->at == 0) return 0;
    ++plan->calls;
    if (plan->calls != plan->at) return 0;
    if (plan->error != 0) { errno = plan->error; return -1; }
    if (length != NULL && plan->max_transfer < *length) *length = plan->max_transfer;
    return 0;
}
ssize_t lsl_read(lsl_fault *plan, int fd, void *buffer, size_t length) {
    if (trigger(plan, &length) != 0) return -1;
    return read(fd, buffer, length);
}
ssize_t lsl_write(lsl_fault *plan, int fd, const void *buffer, size_t length) {
    if (trigger(plan, &length) != 0) return -1;
    return write(fd, buffer, length);
}
int lsl_open(lsl_fault *plan, const char *path, int flags, unsigned mode) {
    if (trigger(plan, NULL) != 0) return -1;
    return open(path, flags, (mode_t)mode);
}
void *lsl_malloc(lsl_fault *plan, size_t bytes) {
    if (trigger(plan, NULL) != 0) return NULL;
    return malloc(bytes);
}
