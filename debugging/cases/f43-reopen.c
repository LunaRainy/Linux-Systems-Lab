/* INTENTIONALLY DEFECTIVE isolated teaching case f43-reopen. */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
int main(void) { char name[]="/tmp/lsl-reopen-XXXXXX"; int fd=mkstemp(name); if(fd<0)return 1; if(write(fd,"abc",3)!=3 || close(fd)<0){unlink(name);return 1;} char observed[10]={0}; for(unsigned i=0;i<9;i++){fd=open(name,O_RDONLY);if(fd<0){unlink(name);return 1;} if(read(fd,&observed[i],1)!=1 || close(fd)<0){unlink(name);return 1;}} int failed=printf("OBSERVATION: got=%s expected=abcabcabc\n",observed)<0; if(unlink(name)<0)failed=1; return failed; }
