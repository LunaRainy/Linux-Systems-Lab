/* INTENTIONALLY DEFECTIVE isolated teaching case f45-syscall. */
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
int main(void){int fd=open("/dev/null",O_WRONLY);if(fd<0)return 1;for(unsigned i=0;i<8192;i++)if(write(fd,"x",1)!=1){close(fd);return 1;}if(close(fd)<0)return 1;return puts("OBSERVATION: writes=8192 bytes=8192")==EOF ? 1:0;}
