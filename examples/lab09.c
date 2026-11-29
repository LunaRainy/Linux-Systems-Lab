#include <stdio.h>
int main(void) {
    FILE *stream = tmpfile();
    if (stream == NULL) { perror("tmpfile"); return 1; }
    int failed = fwrite("xyz", 1, 3, stream) != 3;
    long position = ftell(stream);
    if (position < 0) { perror("ftell"); failed = 1; }
    if (!failed && printf("example09: stdio-position=%ld\n", position) < 0) failed = 1;
    if (fclose(stream) != 0) { perror("fclose"); failed = 1; }
    return failed;
}
