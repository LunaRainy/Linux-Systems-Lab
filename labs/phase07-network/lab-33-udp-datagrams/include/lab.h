#ifndef LSL_LAB33_H
#define LSL_LAB33_H
#include <stddef.h>
#include <stdint.h>
/* Datagram output buffers are caller-owned. Truncation never yields a valid message. */
struct lab33_message { uint32_t id; const unsigned char *payload; size_t length; };
/* Return 0 success, 1 timeout budget exhausted, -1 with errno for local error. */
int lab33_request(uint16_t port, const struct lab33_message *request,
                  unsigned timeout_ms, unsigned retries);

#endif
