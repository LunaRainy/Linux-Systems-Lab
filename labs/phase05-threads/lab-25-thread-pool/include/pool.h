#ifndef LSL_POOL_H
#define LSL_POOL_H
#include <stddef.h>
#include <stdint.h>
typedef struct lab25_pool lab25_pool;
struct lab25_job { void (*run)(void *); void (*destroy)(void *); void *argument; };
struct lab25_stats { uint64_t accepted,completed,rejected,discarded; size_t queued,running,joined; };
enum lab25_shutdown { LAB25_DRAIN, LAB25_DISCARD };
/* Owned result or NULL/errno. threads 1..32, capacity 1..4096. */
lab25_pool *lab25_pool_create(size_t threads, size_t capacity);
/* Borrow pool. wait=0: reject full/-1/EAGAIN; wait=1: wait for capacity.
 * Accept transfers one job reference, run then destroy exactly once.
 * Rejection retains caller ownership. closed: -1/EPIPE. NULL run is invalid. */
int lab25_pool_submit(lab25_pool *pool, struct lab25_job job, int wait);
/* Synchronous, idempotent close. Reject new submits and join all workers.
 * DISCARD skips queued jobs only; running jobs must finish cooperatively. */
int lab25_pool_close(lab25_pool *pool, enum lab25_shutdown policy);
/* Thread-safe snapshot, caller owns out; -1/errno, preserve out on failure. */
int lab25_pool_stats(lab25_pool *pool, struct lab25_stats *out);
/* Consumes a CLOSED pool, only when no other caller accesses it; NULL allowed. */
void lab25_pool_destroy(lab25_pool *pool);
#endif
