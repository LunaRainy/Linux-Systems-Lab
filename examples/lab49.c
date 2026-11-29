/* One owned descriptor lifecycle, not a service implementation. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>
int main(void){
    int fd=open("/dev/null",O_RDONLY);
    if(fd==-1){perror("open");return 1;}
    if(close(fd)==-1){perror("close");return 1;}
    errno=0;
    if(fcntl(fd,F_GETFD)!=-1 || errno!=EBADF)return 1;
    puts("released fd reports EBADF");return 0;
}
