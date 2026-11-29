#ifndef LSL_LAB02_H
#define LSL_LAB02_H
/* result is borrowed, non-NULL. On success write 3*value+7 and return 0.
 * value must be in [-1000,1000]. Error: -1, errno=EINVAL, preserve *result. */
int lab02_transform(int value, int *result);
#endif
