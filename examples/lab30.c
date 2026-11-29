#include <inttypes.h>
#include <stdio.h>
#include <time.h>
int main(void) {
    struct timespec wall, cpu;
    if (clock_gettime(CLOCK_MONOTONIC, &wall) < 0 || clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &cpu) < 0) {
        perror("clock_gettime"); return 1;
    }
    return printf("example30: monotonic seconds=%jd process CPU seconds=%jd; different clocks\n",
                  (intmax_t)wall.tv_sec, (intmax_t)cpu.tv_sec) < 0 ? 1 : 0;
}
