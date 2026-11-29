#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>
int main(void) {
    char name[] = "/tmp/lsl28-XXXXXX";
    int fd = mkstemp(name);
    if (fd < 0) { perror("mkstemp"); return 1; }
    if (unlink(name) < 0 || write(fd, "abc", 3) != 3) { perror("prepare"); close(fd); return 1; }
    void *mapping = mmap(NULL, 3, PROT_READ, MAP_PRIVATE, fd, 0);
    if (mapping == MAP_FAILED) { perror("mmap"); close(fd); return 1; }
    int failed = close(fd) < 0;
    if (!failed && printf("example28: fd closed; mapped byte=%c\n", ((const char *)mapping)[1]) < 0) failed = 1;
    if (munmap(mapping, 3) < 0) { perror("munmap"); failed = 1; }
    return failed;
}
