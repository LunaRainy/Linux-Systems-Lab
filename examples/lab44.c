#include <pthread.h>
#include <stdio.h>
int main(void) { pthread_mutexattr_t attr; int error=pthread_mutexattr_init(&attr); if(error) return 1; int type=-1; error=pthread_mutexattr_gettype(&attr,&type); int failed=error!=0; if(pthread_mutexattr_destroy(&attr)!=0)failed=1; if(!failed && puts("example44: mutex attributes inspected")==EOF)failed=1; return failed; }
