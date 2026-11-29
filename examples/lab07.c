#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <unistd.h>
int main(void) {
    char name[] = "/tmp/lsl07-XXXXXX";
    int first = mkstemp(name);
    if (first < 0) { perror("mkstemp"); return 1; }
    struct stat a, b;
    int failed = fstat(first, &a) < 0;
    int second = dup(first);
    if (second < 0) { perror("dup"); failed = 1; }
    else {
        if (fstat(second, &b) < 0) { perror("fstat"); failed = 1; }
        else if (!failed && printf("example07: same-object=%d\n", a.st_dev == b.st_dev && a.st_ino == b.st_ino) < 0) failed = 1;
        if (close(second) < 0) failed = 1;
    }
    if (unlink(name) < 0) failed = 1;
    if (close(first) < 0) failed = 1;
    if (failed) fputs("example07: resource operation failed\n", stderr);
    return failed;
}
