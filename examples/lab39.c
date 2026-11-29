/* One callback dispatched after poll; no Connection/task ownership solution. */
#include <poll.h>
#include <stdio.h>
#include <unistd.h>
typedef int (*handler)(int);
static int consume_one(int fd){char byte;return read(fd,&byte,1)==1?0:1;}
int main(void){
    int channel[2];
    if(pipe(channel)==-1){perror("pipe");return 1;}
    struct pollfd event={.fd=channel[0],.events=POLLIN};
    handler callback=consume_one;
    int result=1;
    if(write(channel[1],"x",1)!=1)goto done;
    if(poll(&event,1,1000)!=1 || !(event.revents&POLLIN))goto done;
    if(callback(event.fd)!=0)goto done;
    puts("reactor callback consumed=1");result=0;
done:
    if(close(channel[0])==-1)result=1;
    if(close(channel[1])==-1)result=1;
    return result;
}
