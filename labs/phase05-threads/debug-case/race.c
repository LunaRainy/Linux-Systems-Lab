/* Intentionally defective F05-race. Isolated; never use as a normal example. */
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdio.h>
static unsigned counter;
static pthread_barrier_t gate;
static void *run(void *unused) {
    (void)unused;
    int status=pthread_barrier_wait(&gate);
    if(status!=0 && status!=PTHREAD_BARRIER_SERIAL_THREAD) return &counter;
    for(unsigned i=0;i<100000;i++) ++counter;
    return NULL;
}
int main(void) {
    pthread_t threads[8];
    if(pthread_barrier_init(&gate,NULL,8)!=0) return 1;
    for(unsigned i=0;i<8;i++) if(pthread_create(&threads[i],NULL,run,NULL)!=0) return 2;
    for(unsigned i=0;i<8;i++) if(pthread_join(threads[i],NULL)!=0) return 3;
    if(pthread_barrier_destroy(&gate)!=0) return 4;
    return printf("observed=%u expected=800000\n",counter)<0 ? 5:0;
}
