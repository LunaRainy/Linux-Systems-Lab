/* One ready pipe illustrates poll, not a multiclient server. */
#include <poll.h>
#include <stdio.h>
#include <unistd.h>
int main(void) {
    int channel[2]; char byte;
    if(pipe(channel)==-1){perror("pipe");return 1;}
    int result=1;
    if(write(channel[1],"x",1)!=1)goto done;
    struct pollfd item={.fd=channel[0],.events=POLLIN};
    if(poll(&item,1,1000)!=1 || !(item.revents&POLLIN))goto done;
    if(read(channel[0],&byte,1)!=1)goto done;
    printf("poll readable byte=%c\n",byte); result=0;
done:
    if(close(channel[0])==-1)result=1;
    if(close(channel[1])==-1)result=1;
    return result;
}
