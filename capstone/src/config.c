#include "taskd/config.h"
#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>

#if defined(__GNUC__) || defined(__clang__)
__attribute__((format(printf, 3, 4)))
#endif
static int failure(char *error, size_t capacity, const char *format, ...);

static int failure(char *error, size_t capacity, const char *format, ...)
{
    if (error != NULL && capacity > 0) {
        va_list arguments;
        va_start(arguments, format);
        (void)vsnprintf(error, capacity, format, arguments);
        va_end(arguments);
    }
    errno = EINVAL;
    return -1;
}

void taskd_config_defaults(struct taskd_config *config)
{
    if (config == NULL) return;
    *config = (struct taskd_config){
        .host = "127.0.0.1", .port = 9090, .workers = 4,
        .max_connections = 128, .queue_capacity = 128, .max_frame = 65536,
        .recv_limit = 262144, .send_limit = 262144, .idle_timeout_ms = 60000,
        .task_timeout_ms = 5000, .shutdown_grace_ms = 5000
    };
}

int taskd_config_validate(const struct taskd_config *config, char *error, size_t capacity)
{
    if (config == NULL) return failure(error, capacity, "config is NULL");
    if (memchr(config->host, '\0', sizeof config->host) == NULL ||
        strcmp(config->host, "127.0.0.1") != 0)
        return failure(error, capacity, "host must be 127.0.0.1");
    if (config->workers < 1 || config->workers > 32)
        return failure(error, capacity, "workers must be 1..32");
    if (config->max_connections < 1 || config->max_connections > 1024)
        return failure(error, capacity, "max_connections must be 1..1024");
    if (config->queue_capacity < 1 || config->queue_capacity > 4096)
        return failure(error, capacity, "queue_capacity must be 1..4096");
    if (config->max_frame < 1024 || config->max_frame > 65536)
        return failure(error, capacity, "max_frame must be 1024..65536");
    if (config->recv_limit < config->max_frame + 4 || config->recv_limit > 1048576)
        return failure(error, capacity, "recv_limit must fit frame+4 and be <=1048576");
    if (config->send_limit < config->max_frame + 4 || config->send_limit > 1048576)
        return failure(error, capacity, "send_limit must fit frame+4 and be <=1048576");
    /* Values were bounded above before arithmetic; this product cannot overflow. */
    if ((config->recv_limit + config->send_limit) * config->max_connections > 536870912)
        return failure(error, capacity, "connection buffer budget exceeds 512 MiB");
    if (config->idle_timeout_ms < 10 || config->idle_timeout_ms > 3600000)
        return failure(error, capacity, "idle_timeout_ms must be 10..3600000");
    if (config->task_timeout_ms < 10 || config->task_timeout_ms > 600000)
        return failure(error, capacity, "task_timeout_ms must be 10..600000");
    if (config->shutdown_grace_ms < 10 || config->shutdown_grace_ms > 60000)
        return failure(error, capacity, "shutdown_grace_ms must be 10..60000");
    if (error != NULL && capacity > 0) error[0] = '\0';
    return 0;
}

static char *trim(char *text)
{
    while (isspace((unsigned char)*text)) text++;
    size_t length = strlen(text);
    while (length > 0 && isspace((unsigned char)text[length - 1])) text[--length] = '\0';
    return text;
}

static int decimal(const char *text, unsigned long long *output)
{
    if (*text == '\0') return -1;
    for (const unsigned char *cursor = (const unsigned char *)text; *cursor; cursor++)
        if (!isdigit(*cursor)) return -1;
    errno = 0;
    char *end;
    unsigned long long value = strtoull(text, &end, 10);
    if (errno == ERANGE || *end != '\0') return -1;
    *output = value;
    return 0;
}

int taskd_config_load(const char *path, struct taskd_config *output, char *error, size_t capacity)
{
    if (path == NULL || output == NULL) return failure(error, capacity, "path/output is NULL");
    FILE *stream = fopen(path, "r");
    if (stream == NULL) return failure(error, capacity, "cannot open configuration: %s", strerror(errno));
    struct taskd_config candidate;
    taskd_config_defaults(&candidate);
    const char *keys[] = {"host", "port", "workers", "max_connections", "queue_capacity", "max_frame",
                         "recv_limit", "send_limit", "idle_timeout_ms", "task_timeout_ms", "shutdown_grace_ms"};
    unsigned seen = 0;
    int section = 0;
    int result = 0;
    size_t line_number = 0;
    size_t total = 0;
    char buffer[512];
    for (;;) {
        line_number++;
        size_t length = 0;
        int byte;
        while ((byte = fgetc(stream)) != EOF) {
            total++;
            if (byte == 0 || total > 65536 || length == sizeof buffer - 1) {
                result = failure(error, capacity, "line %zu: NUL or configuration/line too long", line_number);
                break;
            }
            buffer[length++] = (char)byte;
            if (byte == '\n') break;
        }
        if (result != 0 || (byte == EOF && length == 0)) break;
        buffer[length] = '\0';
        char *line = trim(buffer);
        if (*line == '\0' || *line == '#' || *line == ';') continue;
        if (*line == '[') {
            if (strcmp(line, "[server]") != 0 || section) {
                result = failure(error, capacity, "line %zu: unknown/duplicate section", line_number);
                break;
            }
            section = 1;
            continue;
        }
        char *equal = strchr(line, '=');
        if (!section || equal == NULL) {
            result = failure(error, capacity, "line %zu: expected [server] key=value", line_number);
            break;
        }
        *equal = '\0';
        char *key = trim(line);
        char *value = trim(equal + 1);
        size_t index = 0;
        while (index < sizeof keys / sizeof keys[0] && strcmp(keys[index], key) != 0) index++;
        if (index == sizeof keys / sizeof keys[0] || (seen & (1u << index))) {
            result = failure(error, capacity, "line %zu: unknown/duplicate key", line_number);
            break;
        }
        seen |= 1u << index;
        if (index == 0) {
            if (strcmp(value, "127.0.0.1") != 0) {
                result = failure(error, capacity, "line %zu: host must be 127.0.0.1", line_number);
                break;
            }
            continue;
        }
        unsigned long long number;
        if (decimal(value, &number) != 0 || number > UINT_MAX) {
            result = failure(error, capacity, "line %zu: invalid unsigned decimal", line_number);
            break;
        }
        switch (index) {
            case 1:
                if (number > 65535) result = failure(error, capacity, "line %zu: port exceeds 65535", line_number);
                else candidate.port = (uint16_t)number;
                break;
            case 2: candidate.workers = (size_t)number; break;
            case 3: candidate.max_connections = (size_t)number; break;
            case 4: candidate.queue_capacity = (size_t)number; break;
            case 5: candidate.max_frame = (size_t)number; break;
            case 6: candidate.recv_limit = (size_t)number; break;
            case 7: candidate.send_limit = (size_t)number; break;
            case 8: candidate.idle_timeout_ms = (unsigned)number; break;
            case 9: candidate.task_timeout_ms = (unsigned)number; break;
            case 10: candidate.shutdown_grace_ms = (unsigned)number; break;
        }
        if (result != 0) break;
    }
    if (ferror(stream)) result = failure(error, capacity, "configuration read error");
    if (fclose(stream) == EOF) result = failure(error, capacity, "configuration close error");
    if (result == 0) result = taskd_config_validate(&candidate, error, capacity);
    if (result == 0) *output = candidate;
    return result;
}

int taskd_config_print_json(FILE *stream, const struct taskd_config *config)
{
    if (stream == NULL || taskd_config_validate(config, NULL, 0) != 0) {
        errno = EINVAL;
        return -1;
    }
    int written = fprintf(stream,
        "{\"host\":\"%s\",\"port\":%u,\"workers\":%zu,\"max_connections\":%zu,"
        "\"queue_capacity\":%zu,\"max_frame\":%zu,\"recv_limit\":%zu,\"send_limit\":%zu,"
        "\"idle_timeout_ms\":%u,\"task_timeout_ms\":%u,\"shutdown_grace_ms\":%u}\n",
        config->host, (unsigned)config->port, config->workers, config->max_connections,
        config->queue_capacity, config->max_frame, config->recv_limit, config->send_limit,
        config->idle_timeout_ms, config->task_timeout_ms, config->shutdown_grace_ms);
    return written < 0 || fflush(stream) == EOF ? -1 : 0;
}
