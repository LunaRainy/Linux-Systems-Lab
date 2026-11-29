#ifndef LSL_LAB39_H
#define LSL_LAB39_H
#include <stddef.h>
#include <stdint.h>
#ifndef LSL_REACTOR_IDENTITY_TYPES_H
#define LSL_REACTOR_IDENTITY_TYPES_H
typedef struct lsl_event_loop lsl_event_loop;
typedef struct lsl_connection lsl_connection;
struct lsl_connection_key { int fd; uint64_t generation; };
#endif
/* Worker owns a copied payload and a value key, never a Connection pointer.
 * EventLoop alone may close descriptors and mutate Connection state. */
/* argv is borrowed. The service owns and releases internally obtained
 * descriptors, mappings, buffers, threads and accepted connections.
 * Return 0 on normal shutdown, nonzero on error, 77 while unimplemented. */
int lab39_run(int argc, char **argv);
#endif
