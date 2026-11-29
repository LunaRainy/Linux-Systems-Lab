#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    const char *value = getenv("LSL_DEMO");
    if (printf("arguments=%d\nenvironment=%s\n", argc - 1,
               value == NULL ? "unset" : value) < 0) {
        return 1;
    }
    for (int index = 1; index < argc; ++index) {
        if (printf("arg[%d]=%s\n", index, argv[index]) < 0) {
            return 1;
        }
    }
    return fflush(stdout) == 0 ? 0 : 1;
}
