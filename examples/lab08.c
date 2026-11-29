#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <unistd.h>
int main(void) {
    char name[] = "/tmp/lsl08-XXXXXX";
    int fd = mkstemp(name);
    if (fd < 0) { perror("mkstemp"); return 1; }
    int failed = ftruncate(fd, 1048576) < 0;
    struct stat metadata;
    if (!failed && fstat(fd, &metadata) < 0) failed = 1;
    if (!failed && printf("example08: logical=%jd allocated=%jd\n", (intmax_t)metadata.st_size,
                          (intmax_t)metadata.st_blocks * 512) < 0) failed = 1;
    if (unlink(name) < 0) failed = 1;
    if (close(fd) < 0) failed = 1;
    if (failed) fputs("example08: resource operation failed\n", stderr);
    return failed;
}
