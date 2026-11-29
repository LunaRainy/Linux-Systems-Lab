#ifndef LSL_REPAIR41_H
#define LSL_REPAIR41_H
#include <stddef.h>
/* Borrow array/out; copy one in-range item. 0=success; -1/EINVAL preserves out. */
int lab41_lookup(const int *array,size_t count,size_t index,int *out);
#endif
