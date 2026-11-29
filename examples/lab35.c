#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void)
{
    int pair[2];
    if (socketpair(AF_UNIX,SOCK_STREAM,0,pair)==-1) { perror("socketpair"); return 1; }
    int failed = 0;
    if (shutdown(pair[0],SHUT_WR)==-1) failed = 1;
    char byte;
    if (!failed && read(pair[1],&byte,1)!=0) failed = 1;
    if (!failed && write(pair[1],"x",1)!=1) failed = 1;
    if (!failed && (read(pair[0],&byte,1)!=1 || byte!='x')) failed = 1;
    if (close(pair[0])==-1) failed = 1;
    if (close(pair[1])==-1) failed = 1;
    if (failed) { fputs("half-close observation failed\n",stderr); return 1; }
    return puts("half-close-eof") == EOF ? 1 : 0;
}
