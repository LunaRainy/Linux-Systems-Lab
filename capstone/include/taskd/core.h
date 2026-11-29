#ifndef TASKD_CORE_H
#define TASKD_CORE_H
#include "taskd/config.h"
#include <stdint.h>

enum taskd_opcode { TASKD_PING=1, TASKD_ECHO=2, TASKD_COUNT=3, TASKD_HASH=4, TASKD_STATS=5 };
enum taskd_status { TASKD_OK=0, TASKD_BAD_OPCODE=1, TASKD_BAD_LENGTH=2, TASKD_BUSY=3,
    TASKD_TIMEOUT=4, TASKD_INTERNAL=5, TASKD_SHUTDOWN=6, TASKD_BAD_ARGUMENT=7 };

/* Loop exclusively owns sockets and connection records. Workers never borrow pointers to them. */
struct taskd_connection_key { uint64_t slot; uint64_t generation; };
/* Task/result own payload copies. key+sequence identify stale results and response order. */
struct taskd_task { struct taskd_connection_key key; uint64_t sequence; uint64_t deadline_ns;
    unsigned char opcode; unsigned char *payload; size_t length; };
struct taskd_result { struct taskd_connection_key key; uint64_t sequence; unsigned char status;
    unsigned char *payload; size_t length; };
struct taskd_protocol;
struct taskd_pool;

/* Input is borrowed during feed; completed frames become owned task copies. 0 or -1/errno. */
int taskd_protocol_feed(struct taskd_protocol *, const unsigned char *, size_t);
/* Submit transfers ownership only on success. Queue-full leaves ownership with caller. */
int taskd_pool_submit(struct taskd_pool *, struct taskd_task *);
/* Graceful close rejects submissions, drains/cancels by policy, joins every created worker. */
int taskd_pool_close(struct taskd_pool *, unsigned grace_ms);
/* Work completion: eventfd notification and a bounded owned result queue, no socket access. */
int taskd_execute(const struct taskd_task *, struct taskd_result *);
/* Config is borrowed for the complete run. Control path is test-build-only and caller-owned. */
int taskd_run(const struct taskd_config *, const char *test_control_path);
#endif
