#ifndef LSL_LAB49_H
#define LSL_LAB49_H
#include <stddef.h>
#include <stdint.h>
#ifndef LSL_TASK_LIFECYCLE_TYPES_H
#define LSL_TASK_LIFECYCLE_TYPES_H
struct task_key { uint64_t id; uint64_t connection_generation; };
enum task_state { TASK_QUEUED, TASK_RUNNING, TASK_COMPLETED, TASK_TIMED_OUT, TASK_REJECTED };
#endif
/* argv data is borrowed. Implementation owns all internally created buffers,
 * FILEs/fds, threads and connections; release them on success and failure.
 * Return codes and ownership transitions are defined in TASK.md. */
int lab49_run(int argc, char **argv);
#endif
