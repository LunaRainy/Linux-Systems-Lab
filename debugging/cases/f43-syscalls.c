/* INTENTIONALLY DEFECTIVE isolated teaching case f43-syscalls. */
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>
int main(void) { int fd=open("/dev/zero",O_RDONLY);if(fd<0)return 1;unsigned total=0;for(unsigned i=0;i<4096;i++){unsigned char byte;if(read(fd,&byte,1)!=1){close(fd);return 1;}total+=byte;}int failed=close(fd)<0; if(printf("OBSERVATION: bytes=4096 checksum=%u\n",total)<0)failed=1;return failed; }
