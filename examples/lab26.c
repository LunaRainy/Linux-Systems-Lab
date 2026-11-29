#include <stdio.h>
#include <stdlib.h>
static int initialized = 17;
static int zero_initialized;
int main(void) {
    int local = 23;
    int *heap = malloc(sizeof *heap);
    if (heap == NULL) { perror("malloc"); return 1; }
    *heap = 31;
    int failed = printf("example26: data=%p bss=%p stack=%p malloc=%p values=%d,%d,%d,%d\n",
                        (void *)&initialized, (void *)&zero_initialized, (void *)&local,
                        (void *)heap, initialized, zero_initialized, local, *heap) < 0;
    free(heap);
    return failed;
}
