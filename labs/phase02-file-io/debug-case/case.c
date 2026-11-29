/* Intentionally defective, isolated F02 teaching case; do not reuse. */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void) {
    int pair[2];
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, pair) < 0) { perror("socketpair"); return 1; }
    int size = 1024;
    int flags = fcntl(pair[0], F_GETFL);
    if (flags < 0 || setsockopt(pair[0], SOL_SOCKET, SO_SNDBUF, &size, sizeof size) < 0 ||
        fcntl(pair[0], F_SETFL, flags | O_NONBLOCK) < 0) {
        perror("configuration"); close(pair[0]); close(pair[1]); return 1;
    }
    char data[65536];
    memset(data, 'x', sizeof data);
    ssize_t sent = write(pair[0], data, sizeof data);
    if (sent < 0) perror("write");
    if (close(pair[0]) < 0) { close(pair[1]); return 1; }
    size_t received = 0;
    ssize_t count;
    while ((count = read(pair[1], data, sizeof data)) > 0) received += (size_t)count;
    int failed = count < 0 || close(pair[1]) < 0;
    if (printf("expected=65536 received=%zu reported-success=%d\n", received, !failed) < 0) failed = 1;
    return failed;
}
