#ifndef LSL_LAB36_H
#define LSL_LAB36_H
/* argv is borrowed. The service owns and releases internally obtained
 * descriptors, mappings, buffers, threads and accepted connections.
 * Return 0 on normal shutdown, nonzero on error, 77 while unimplemented. */
int lab36_run(int argc, char **argv);
#endif
