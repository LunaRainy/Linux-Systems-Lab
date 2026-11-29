#ifndef LSL_LAB05_H
#define LSL_LAB05_H
/* Read-only inspector. argv is borrowed. Own/close all files you open.
 * Do not execute the inspected file. Return 0 success, 2 syntax error,
 * 1 I/O or invalid/unsupported ELF error. No partial JSON on failure. */
int lab05_run(int argc, char **argv);
#endif
