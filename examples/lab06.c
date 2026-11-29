#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
int main(void) {
    char name[] = "/tmp/lsl06-XXXXXX";
    int fd = mkstemp(name);
    if (fd < 0) { perror("mkstemp"); return 1; }
    int failed = 0;
    if (unlink(name) < 0) { perror("unlink"); failed = 1; }
    if (!failed && (write(fd, "abcde", 5) != 5 || lseek(fd, 2, SEEK_SET) != 2)) {
        perror("prepare"); failed = 1;
    }
    char byte = 0;
    if (!failed && read(fd, &byte, 1) != 1) { perror("read"); failed = 1; }
    if (!failed && printf("example06: offset=2 byte=%c\n", byte) < 0) failed = 1;
    if (close(fd) < 0) { perror("close"); failed = 1; }
    return failed;
}
