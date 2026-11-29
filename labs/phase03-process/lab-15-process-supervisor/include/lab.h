#ifndef LSL_LAB15_H
#define LSL_LAB15_H
#include <stddef.h>
#include <sys/types.h>
enum lab15_state { LAB15_RUNNING, LAB15_WAITING, LAB15_STOPPING, LAB15_STOPPED, LAB15_DONE };
struct lab15_spec { const char *name; char *const *argv; unsigned restarts; unsigned delay_ms; unsigned timeout_ms; };
/* Supervisor copies argv, owns its bounded table and each spawned process group. */
struct lab15_supervisor;
/* Return 0 for normal EOF/quit, -1 with errno for unrecoverable local failure. */
int lab15_serve(int control_fd, int event_fd);

#endif
