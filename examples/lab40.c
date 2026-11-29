/* A bounded local sender observes kernel backpressure, not service logic. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void){
    int pair[2];
    if(socketpair(AF_UNIX,SOCK_STREAM,0,pair)==-1){perror("socketpair");return 1;}
    int result=1,bytes=4096;
    if(setsockopt(pair[0],SOL_SOCKET,SO_SNDBUF,&bytes,sizeof bytes)==-1)goto done;
    int flags=fcntl(pair[0],F_GETFL);
    if(flags==-1 || fcntl(pair[0],F_SETFL,flags|O_NONBLOCK)==-1)goto done;
    char buffer[4096]={0}; size_t total=0;
    while(total<1024*1024){
        ssize_t n=send(pair[0],buffer,sizeof buffer,0);
        if(n>0){total+=(size_t)n;continue;}
        if(n==-1 && errno==EINTR)continue;
        if(n==-1 && (errno==EAGAIN || errno==EWOULDBLOCK)){puts("EAGAIN backpressure observed");result=0;}
        break;
    }
done:
    if(close(pair[0])==-1)result=1;
    if(close(pair[1])==-1)result=1;
    return result;
}
