/* socketpair gives two connected local stream ends, without a server/path.
 * Change the three bytes; recv may return fewer bytes than requested. */
#include <errno.h>
#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>

int main(void)
{
    int fd[2];
    const char message[] = "abc";
    char bytes[3];
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, fd) == -1) { perror("socketpair"); return 1; }
    int status = 1;
    size_t offset = 0;
    while (offset < 3) {
        ssize_t sent = send(fd[0], message + offset, 3 - offset, 0);
        if (sent == -1 && errno == EINTR) continue;
        if (sent <= 0) { fputs("send failed/zero\n", stderr); goto done; }
        offset += (size_t)sent;
    }
    size_t count = 0;
    while (count < sizeof bytes) {
        ssize_t got = recv(fd[1], bytes + count, sizeof bytes - count, 0);
        if (got == -1 && errno == EINTR) continue;
        if (got <= 0) { fputs("recv failed/EOF\n", stderr); goto done; }
        count += (size_t)got;
    }
    printf("unix stream bytes=%zu\n", count);
    status = 0;
done:
    if (close(fd[0]) == -1) status = 1;
    if (close(fd[1]) == -1) status = 1;
    return status;
}
