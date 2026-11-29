#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
int main(void) { int fd=open("/dev/null",O_RDONLY); if(fd<0){perror("open");return 1;} int failed=printf("example43: owned descriptor acquired\n")<0; if(close(fd)<0){perror("close");failed=1;} return failed; }
