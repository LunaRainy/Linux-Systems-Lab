#ifndef LSL_LAB16_H
#define LSL_LAB16_H
/* argv strings are borrowed for this call only. Return 0 for success, nonzero
 * for an error, 77 while unimplemented. Own and release every fd, mapping,
 * named object, child or thread created internally; never release caller data.
 * Input/output and state contracts are specified in TASK.md. */
int lab16_transfer(int argc, char **argv);
#endif
