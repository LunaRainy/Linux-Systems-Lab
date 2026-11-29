/* Intentionally defective F06 teaching case; isolated from normal builds. */
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    unsigned char *data = malloc(8);
    if (data == NULL) return 1;
    for (unsigned i = 0; i < 8; ++i) data[i] = (unsigned char)(i+1);
    unsigned char *view = data;
    free(data);
    unsigned sum = 0;
    for (unsigned i = 0; i < 8; ++i) sum += view[i];
    return printf("sum=%u\n", sum) < 0 ? 1 : 0;
}
