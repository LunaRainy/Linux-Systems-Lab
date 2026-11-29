#ifndef LSL_LAB23_H
#define LSL_LAB23_H
#include <stddef.h>
#include <stdint.h>
typedef struct lab23_queue lab23_queue;
/* create returns owned queue or NULL/errno; capacity 1..4096. */
lab23_queue *lab23_queue_create(size_t capacity);
/* Copy value into bounded queue. Block while full/open; closed: -1/EPIPE. */
int lab23_queue_push(lab23_queue *queue, uint64_t value);
/* Borrow out; 1=value, 0=closed+empty, -1/errno=error; preserve out without value. */
int lab23_queue_pop(lab23_queue *queue, uint64_t *out);
/* Idempotent close, wakes both producer and consumer waiters. */
int lab23_queue_close(lab23_queue *queue);
/* Caller must join all users before destroy; consume owned queue, NULL allowed. */
void lab23_queue_destroy(lab23_queue *queue);
#endif
