#ifndef LSL_LAB50_H
#define LSL_LAB50_H
/* argv data is borrowed. Implementation owns all internally created buffers,
 * FILEs/fds, threads and connections; release them on success and failure.
 * Return codes and ownership transitions are defined in TASK.md. */
int lab50_run(int argc, char **argv);
#endif
