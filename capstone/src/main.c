#include "taskd/config.h"
#include "taskd/core.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int usage(void)
{
    int written = puts("taskd --config FILE [--port 0..65535]\n"
         "taskd --check-config FILE\n"
         "taskd --help\n"
         "Test build only: --test-control PRIVATE_UNIX_PATH");
    int flushed = fflush(stdout);
    return written == EOF || flushed == EOF ? -1 : 0;
}

int main(int argc, char **argv)
{
    const char *path = NULL;
    const char *control = NULL;
    int check = 0;
    unsigned long port = 0;
    int port_override = 0;
    for (int index = 1; index < argc; index++) {
        const char *argument = argv[index];
        if (strcmp(argument, "--help") == 0 && argc == 2) {
            if (usage() != 0) { fputs("help output failed\n", stderr); return 2; }
            return 0;
        }
        if ((strcmp(argument, "--config") == 0 || strcmp(argument, "--check-config") == 0) && index + 1 < argc && path == NULL) {
            check = strcmp(argument, "--check-config") == 0;
            path = argv[++index];
        } else if (strcmp(argument, "--port") == 0 && index + 1 < argc && !port_override) {
            const char *text = argv[++index];
            if (*text == '\0' || strspn(text, "0123456789") != strlen(text)) {
                fputs("invalid port\n", stderr); return 2;
            }
            errno = 0;
            char *end;
            port = strtoul(text, &end, 10);
            if (errno == ERANGE || *end != '\0' || port > 65535) { fputs("invalid port\n", stderr); return 2; }
            port_override = 1;
        } else if (strcmp(argument, "--test-control") == 0 && index + 1 < argc && control == NULL) {
#ifdef TASKD_ENABLE_TEST_HOOKS
            control = argv[++index];
#else
            fputs("test hooks are unavailable in the production binary\n", stderr); return 2;
#endif
        } else { fputs("invalid arguments; use --help\n", stderr); return 2; }
    }
    if (path == NULL || (check && (control != NULL || port_override))) {
        fputs("--config FILE or --check-config FILE is required\n", stderr); return 2;
    }
    struct taskd_config config;
    char error[256];
    if (taskd_config_load(path, &config, error, sizeof error) != 0) {
        fprintf(stderr, "configuration: %s\n", error); return 2;
    }
    if (check) return taskd_config_print_json(stdout, &config) == 0 ? 0 : 2;
    if (port_override) config.port = (uint16_t)port;
    /* TODO(LAB-49): Remove the explicit stub diagnostic only after implementing taskd_run. */
    if (taskd_run(&config, control) != 0) {
        fputs("Taskd NOT_IMPLEMENTED: learner server/pool/protocol core remains TODO\n", stderr);
        return 77;
    }
    return 0;
}
