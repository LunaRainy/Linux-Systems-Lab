/* Intentionally defective F05-deadlock. Run only with bounded supervisor. */
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdio.h>
#include <stdint.h>
static pthread_mutex_t locks[2]={PTHREAD_MUTEX_INITIALIZER,PTHREAD_MUTEX_INITIALIZER};
static pthread_barrier_t gate;
static void *run(void *argument) {
    size_t first=(size_t)(uintptr_t)argument, second=1-first;
    if(pthread_mutex_lock(&locks[first])!=0) return &locks[first];
    int status=pthread_barrier_wait(&gate);
    if(status!=0 && status!=PTHREAD_BARRIER_SERIAL_THREAD) return &locks[first];
    if(pthread_mutex_lock(&locks[second])!=0) return &locks[first];
    if(pthread_mutex_unlock(&locks[second])!=0 || pthread_mutex_unlock(&locks[first])!=0) return &locks[first];
    return NULL;
}
int main(void) {
    pthread_t threads[2];
    if(pthread_barrier_init(&gate,NULL,2)!=0) return 1;
    if(pthread_create(&threads[0],NULL,run,(void*)(uintptr_t)0)!=0 ||
       pthread_create(&threads[1],NULL,run,(void*)(uintptr_t)1)!=0) return 2;
    for(unsigned i=0;i<2;i++) if(pthread_join(threads[i],NULL)!=0) return 3;
    if(pthread_barrier_destroy(&gate)!=0) return 4;
    for(unsigned i=0;i<2;i++) if(pthread_mutex_destroy(&locks[i])!=0) return 5;
    return puts("finished")==EOF ? 6:0;
}
