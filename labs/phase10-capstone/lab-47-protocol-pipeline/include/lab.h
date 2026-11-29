#ifndef LSL_LAB47_H
#define LSL_LAB47_H
/* argv data is borrowed. Implementation owns all internally created buffers,
 * FILEs/fds, threads and connections; release them on success and failure.
 * Return codes and ownership transitions are defined in TASK.md. */
int lab47_run(int argc, char **argv);
#endif
