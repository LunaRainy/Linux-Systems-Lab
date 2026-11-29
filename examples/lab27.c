#include <stdio.h>
#include <stdlib.h>
int main(void) {
    unsigned char *owned = malloc(2);
    if (owned == NULL) { perror("malloc"); return 1; }
    owned[0] = 7; owned[1] = 9;
    unsigned char *candidate = realloc(owned, 8);
    if (candidate == NULL) { perror("realloc"); free(owned); return 1; }
    owned = candidate;
    /* The additional bytes have not been initialized; do not read them. */
    int failed = printf("example27: preserved=%u,%u\n", (unsigned)owned[0], (unsigned)owned[1]) < 0;
    free(owned);
    return failed;
}
