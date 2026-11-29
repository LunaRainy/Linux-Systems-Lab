/* Intentional safe training fault, excluded from normal examples. */
#include <stdio.h>
#include <sys/epoll.h>
#include <unistd.h>
int main(void){
    int fd[2];char byte;
    if(pipe(fd)==-1)return 1;
    int ep=epoll_create1(EPOLL_CLOEXEC);
    if(ep==-1){close(fd[0]);close(fd[1]);return 1;}
    struct epoll_event item={.events=EPOLLIN|EPOLLET,.data.fd=fd[0]},out;
    int result=1;
    if(epoll_ctl(ep,EPOLL_CTL_ADD,fd[0],&item)==-1)goto done;
    if(write(fd[1],"ab",2)!=2)goto done;
    if(epoll_wait(ep,&out,1,1000)!=1 || read(fd[0],&byte,1)!=1)goto done;
    if(epoll_wait(ep,&out,1,-1)==-1)goto done;
    result=0;
done:
    if(close(ep)==-1)result=1;
    if(close(fd[0])==-1)result=1;
    if(close(fd[1])==-1)result=1;
    return result;
}
