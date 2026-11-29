#ifndef LSL_LAB34_H
#define LSL_LAB34_H
#include <stddef.h>
#include <stdint.h>
struct lab34_options { int reuseaddr; int keepalive; int nodelay; int sndbuf; int rcvbuf; };
/* Caller owns six-byte output; values are encoded independently of host endian. */
int lab34_encode(uint32_t value32, uint16_t value16, unsigned char output[6]);
/* fd is borrowed, observed is caller-owned; return 0 or -1 with errno. */
int lab34_apply(int fd, const struct lab34_options *requested, struct lab34_options *observed);

#endif
