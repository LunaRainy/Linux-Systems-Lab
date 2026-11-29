#include <arpa/inet.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
int main(void)
{
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd == -1) { perror("socket"); return 1; }
    struct sockaddr_in address = {0};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    int failed = 0;
    if (bind(fd,(struct sockaddr *)&address,sizeof address)==-1) failed = 1;
    socklen_t size = sizeof address;
    if (!failed && getsockname(fd,(struct sockaddr *)&address,&size)==-1) failed = 1;
    struct timeval timeout = {1,0};
    if (!failed && setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof timeout)==-1) failed = 1;
    const char payload[] = "udp-boundary";
    if (!failed && sendto(fd,payload,sizeof payload-1,0,(struct sockaddr *)&address,sizeof address)!=(ssize_t)(sizeof payload-1)) failed = 1;
    char buffer[32];
    if (!failed) {
        ssize_t got = recvfrom(fd,buffer,sizeof buffer,0,NULL,NULL);
        if (got != (ssize_t)(sizeof payload-1) || memcmp(buffer,payload,sizeof payload-1)!=0) failed = 1;
    }
    if (close(fd)==-1) failed = 1;
    if (failed) { perror("UDP example"); return 1; }
    return puts("udp-boundary") == EOF ? 1 : 0;
}
