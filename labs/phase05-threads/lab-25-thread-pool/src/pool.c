#include "pool.h"
#include <errno.h>
/* TODO(LAB-25): Define workers, bounded job storage, lifecycle and counters. */
struct lab25_pool { size_t capacity; };
lab25_pool *lab25_pool_create(size_t threads,size_t capacity) { (void)threads; (void)capacity; errno=ENOSYS; return NULL; }
int lab25_pool_submit(lab25_pool *pool,struct lab25_job job,int wait) { (void)pool; (void)job; (void)wait; errno=ENOSYS; return -1; }
int lab25_pool_close(lab25_pool *pool,enum lab25_shutdown policy) { (void)pool; (void)policy; errno=ENOSYS; return -1; }
int lab25_pool_stats(lab25_pool *pool,struct lab25_stats *out) { (void)pool; (void)out; errno=ENOSYS; return -1; }
void lab25_pool_destroy(lab25_pool *pool) { (void)pool; /* Stub owns no allocation. */ }
