#ifndef LSL_LAB12_H
#define LSL_LAB12_H
#include <stddef.h>
#include <sys/types.h>
/* argv is NULL-terminated and borrowed. The caller retains all string ownership. */
struct lab12_options { int close_on_exec_fd; char *const *argv; };
/* Return mapped child status; return 2 for local setup/argument failure. */
int lab12_execute(const struct lab12_options *options);

#endif
