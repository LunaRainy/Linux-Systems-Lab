/* Drain a nonblocking pipe after an ET event; no framing/server solution. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/epoll.h>
#include <unistd.h>
int main(void) {
    int channel[2];
    if(pipe(channel)==-1){perror("pipe");return 1;}
    int ep=epoll_create1(EPOLL_CLOEXEC),result=1;
    if(ep==-1)goto done;
    int flags=fcntl(channel[0],F_GETFL);
    if(flags==-1 || fcntl(channel[0],F_SETFL,flags|O_NONBLOCK)==-1)goto done;
    struct epoll_event watch={.events=EPOLLIN|EPOLLET,.data.fd=channel[0]},event;
    if(epoll_ctl(ep,EPOLL_CTL_ADD,channel[0],&watch)==-1)goto done;
    if(write(channel[1],"xy",2)!=2 || epoll_wait(ep,&event,1,1000)!=1)goto done;
    size_t count=0; char byte;
    for(;;){
        ssize_t n=read(channel[0],&byte,1);
        if(n==1){++count;continue;}
        if(n==-1 && errno==EINTR)continue;
        if(n==-1 && (errno==EAGAIN || errno==EWOULDBLOCK))break;
        goto done;
    }
    printf("epoll drained bytes=%zu\n",count);result=count==2?0:1;
done:
    if(ep!=-1 && close(ep)==-1)result=1;
    if(close(channel[0])==-1)result=1;
    if(close(channel[1])==-1)result=1;
    return result;
}
