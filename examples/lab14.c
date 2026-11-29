#include <errno.h>
#include <stdio.h>
#include <unistd.h>
int main(void)
{
    int copy = dup(STDOUT_FILENO);
    if (copy == -1) { perror("dup"); return 1; }
    const char text[] = "duplicate-descriptor\n";
    size_t offset = 0;
    while (offset < sizeof text - 1) {
        ssize_t n = write(copy, text + offset, sizeof text - 1 - offset);
        if (n == -1 && errno == EINTR) continue;
        if (n <= 0) { perror("write"); close(copy); return 1; }
        offset += (size_t)n;
    }
    if (close(copy) == -1) { perror("close"); return 1; }
    return 0;
}
