#include "taskd/config.h"
#include "taskd/log.h"
#include <errno.h>
#include <stdio.h>
#include <string.h>

#define CHECK(condition) do { cases++; if (!(condition)) { fprintf(stderr, "config API check failed at line %d\n", __LINE__); return 1; } } while (0)
int main(void)
{
    unsigned cases = 0;
    char error[128];
    struct taskd_config config;
    taskd_config_defaults(NULL);
    taskd_config_defaults(&config);
    CHECK(config.port == 9090 && config.workers == 4 && config.max_frame == 65536);
    CHECK(taskd_config_validate(&config, error, sizeof error) == 0 && error[0] == '\0');
    CHECK(taskd_config_validate(NULL, error, sizeof error) == -1);
    CHECK(taskd_config_load(NULL, &config, error, sizeof error) == -1);
    CHECK(taskd_config_load("unused", NULL, NULL, 0) == -1);
    CHECK(taskd_config_print_json(NULL, &config) == -1);
    struct taskd_config original = config;
    memset(config.host, 'x', sizeof config.host);
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    memcpy(config.host, "0.0.0.0", 8);
    CHECK(taskd_config_validate(&config, error, sizeof error) == -1);
    config = original;
    config.workers = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.max_connections = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.queue_capacity = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.max_frame = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.recv_limit = 1;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.send_limit = 1;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.max_connections = 1024;
    config.recv_limit = config.send_limit = 1048576;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.idle_timeout_ms = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.task_timeout_ms = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    config = original;
    config.shutdown_grace_ms = 0;
    CHECK(taskd_config_validate(&config, NULL, 0) == -1);
    FILE *stream = tmpfile();
    CHECK(stream != NULL);
    CHECK(taskd_config_print_json(stream, &config) == -1);
    CHECK(fclose(stream) == 0);
    CHECK(taskd_log(NULL, TASKD_LOG_INFO, "message") == -1);
    stream = tmpfile();
    CHECK(stream != NULL);
    CHECK(taskd_log(stream, TASKD_LOG_INFO, NULL) == -1);
    CHECK(taskd_log(stream, (enum taskd_log_level)-1, "message") == -1);
    CHECK(taskd_log(stream, (enum taskd_log_level)4, "message") == -1);
    char oversized[4098];
    memset(oversized, 'x', sizeof oversized);
    oversized[sizeof oversized - 1] = '\0';
    CHECK(taskd_log(stream, TASKD_LOG_INFO, oversized) == -1);
    CHECK(taskd_log(stream, TASKD_LOG_INFO, "hello\nworld\177") == 0);
    rewind(stream);
    char line[64];
    CHECK(fgets(line, sizeof line, stream) != NULL && strcmp(line, "[INFO] hello.world.\n") == 0);
    CHECK(fclose(stream) == 0);
    stream = fopen("/dev/full", "w");
    CHECK(stream != NULL);
    CHECK(taskd_log(stream, TASKD_LOG_ERROR, "injected ENOSPC") == -1);
    taskd_config_defaults(&config);
    clearerr(stream);
    CHECK(taskd_config_print_json(stream, &config) == -1);
    CHECK(ferror(stream) != 0); /* The failed flush, rather than a later close, is the evidence. */
    int close_result = fclose(stream);
    if (close_result == EOF && errno != ENOSPC) {
        perror("unexpected close error");
        return 1;
    }
    printf("configuration API checks=%u\n", cases);
    return 0;
}
