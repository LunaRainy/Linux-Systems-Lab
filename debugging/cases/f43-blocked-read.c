/* INTENTIONALLY DEFECTIVE isolated teaching case f43-blocked-read. */
#include <unistd.h>
#include <stdio.h>
int main(void) { int fd[2]; if(pipe(fd)<0)return 1; puts("OBSERVATION: waiting for pipe EOF");fflush(stdout); char value; ssize_t count=read(fd[0],&value,1); int failed=count<0; if(close(fd[0])<0 || close(fd[1])<0)failed=1; return failed; }
