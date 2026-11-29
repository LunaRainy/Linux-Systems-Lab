/* A one-shot timerfd, independent from the integration assignment. */
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/timerfd.h>
#include <unistd.h>
int main(void){
    int fd=timerfd_create(CLOCK_MONOTONIC,TFD_CLOEXEC);
    if(fd==-1){perror("timerfd_create");return 1;}
    struct itimerspec timer={.it_value={.tv_sec=0,.tv_nsec=1000000}};
    int result=1;
    if(timerfd_settime(fd,0,&timer,NULL)==-1)goto done;
    uint64_t expirations=0; ssize_t n;
    do {n=read(fd,&expirations,sizeof expirations);}while(n==-1 && errno==EINTR);
    if(n==(ssize_t)sizeof expirations && expirations>=1){puts("timer event observed");result=0;}
done:
    if(close(fd)==-1)result=1;
    return result;
}
