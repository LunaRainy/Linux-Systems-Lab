#ifndef LSL_PARSE_H
#define LSL_PARSE_H
#include <stdint.h>
/* Borrow text/out. Accept complete decimal [-1000000000,1000000000].
 * Return 0 and write *out; otherwise -1, errno=EINVAL, leave *out unchanged. */
int lab03_parse(const char *text, int32_t *out);
#endif
