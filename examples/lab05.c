#include <stdio.h>

int main(void)
{
    FILE *maps = fopen("/proc/self/maps", "r");
    if (maps == NULL) {
        perror("/proc/self/maps");
        return 1;
    }
    char line[4096];
    if (fgets(line, sizeof line, maps) == NULL) {
        if (ferror(maps)) perror("read maps");
        else fputs("maps unexpectedly empty\n", stderr);
        (void)fclose(maps);
        return 1;
    }
    int failed = puts("mapping sample:") == EOF || fputs(line, stdout) == EOF;
    if (fclose(maps) != 0) {
        perror("close maps");
        failed = 1;
    }
    return failed;
}
