#include "queue.h"
#include <errno.h>
/* TODO(LAB-23): Define bounded storage, mutex, conditions and close state. */
struct lab23_queue { size_t capacity; };
lab23_queue *lab23_queue_create(size_t capacity) { (void)capacity; errno=ENOSYS; return NULL; }
int lab23_queue_push(lab23_queue *queue, uint64_t value) { (void)queue; (void)value; errno=ENOSYS; return -1; }
int lab23_queue_pop(lab23_queue *queue, uint64_t *out) { (void)queue; (void)out; errno=ENOSYS; return -1; }
int lab23_queue_close(lab23_queue *queue) { (void)queue; errno=ENOSYS; return -1; }
void lab23_queue_destroy(lab23_queue *queue) { (void)queue; /* No allocation exists in the stub. */ }
