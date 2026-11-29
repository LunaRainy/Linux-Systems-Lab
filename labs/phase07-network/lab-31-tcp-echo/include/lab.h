#ifndef LSL_LAB31_H
#define LSL_LAB31_H
#include <stddef.h>
#include <stdint.h>
/* All returned descriptors are owned by caller and closed on every exit path. */
int lab31_listen(uint16_t requested_port, uint16_t *actual_port);
/* Echo one connection with bounded buffers; return 0 or -1 with errno. */
int lab31_echo(int connection_fd, size_t io_chunk, size_t byte_limit);

#endif
