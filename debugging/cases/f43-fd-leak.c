/* INTENTIONALLY DEFECTIVE isolated teaching case f43-fd-leak. */
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>
int main(void) { for(unsigned i=0;i<48;i++) if(open("/dev/null",O_RDONLY)<0){perror("open");return 1;} return puts("OBSERVATION: 48 work iterations finished")==EOF ? 1:0; }
