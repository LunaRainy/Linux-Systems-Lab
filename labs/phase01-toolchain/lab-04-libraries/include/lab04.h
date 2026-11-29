#ifndef LSL_LAB04_H
#define LSL_LAB04_H
/* Borrow output; on success write input*2 and return 0.
 * Valid input [-1000000,1000000], output != NULL.
 * Invalid input: -1, errno=EINVAL, preserve output; no retained resources. */
int lab04_scale(int input, int *output);
#endif
