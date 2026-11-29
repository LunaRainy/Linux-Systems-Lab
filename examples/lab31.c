#include <arpa/inet.h>
#include <stdio.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
int main(void)
{
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd == -1) { perror("socket"); return 1; }
    struct sockaddr_in address = {0};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = 0;
    int failed = 0;
    if (bind(fd, (struct sockaddr *)&address, sizeof address) == -1) { perror("bind"); failed = 1; }
    socklen_t length = sizeof address;
    if (!failed && getsockname(fd, (struct sockaddr *)&address, &length) == -1) { perror("getsockname"); failed = 1; }
    if (!failed && ntohs(address.sin_port) == 0) failed = 1;
    if (close(fd) == -1) { perror("close"); failed = 1; }
    if (!failed && puts("loopback-bound") == EOF) failed = 1;
    return failed;
}
