#ifndef TASKD_CONFIG_H
#define TASKD_CONFIG_H
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct taskd_config {
    char host[16];
    uint16_t port;
    size_t workers;
    size_t max_connections;
    size_t queue_capacity;
    size_t max_frame;
    size_t recv_limit;
    size_t send_limit;
    unsigned idle_timeout_ms;
    unsigned task_timeout_ms;
    unsigned shutdown_grace_ms;
};

/* Caller owns config. No allocation or descriptor ownership escapes this API. */
void taskd_config_defaults(struct taskd_config *config);
/* Return 0 or -1/EINVAL; bounded error string is optional. */
int taskd_config_validate(const struct taskd_config *config, char *error, size_t capacity);
/* Transactional: output is unchanged on failure. INI is opened and closed here. */
int taskd_config_load(const char *path, struct taskd_config *output, char *error, size_t capacity);
/* Write normalized configuration to caller's stream; 0 or -1. */
int taskd_config_print_json(FILE *stream, const struct taskd_config *config);
#endif
