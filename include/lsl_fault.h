#ifndef LSL_FAULT_H
#define LSL_FAULT_H
#include <stddef.h>
#include <sys/types.h>
/* Per-test plan, owned by calling thread. No shared global state or host changes.
 * at: one-based call index, 0 disables; error=0 means cap successful transfer.
 * A plan is specific to a single operation stream; use one context per stream. */
typedef struct { size_t calls; size_t at; int error; size_t max_transfer; } lsl_fault;
ssize_t lsl_read(lsl_fault *plan, int fd, void *buffer, size_t length);
ssize_t lsl_write(lsl_fault *plan, int fd, const void *buffer, size_t length);
int lsl_open(lsl_fault *plan, const char *path, int flags, unsigned mode);
void *lsl_malloc(lsl_fault *plan, size_t bytes);
#endif
