#include <pthread.h>
#include <stdio.h>
#include <errno.h>
int main(void) {
    pthread_mutex_t mutex;
    int error=pthread_mutex_init(&mutex,NULL); if(error) return 1;
    error=pthread_mutex_lock(&mutex); if(error) { (void)pthread_mutex_destroy(&mutex); return 1; }
    int busy=pthread_mutex_trylock(&mutex);
    int failed=busy!=EBUSY;
    if(pthread_mutex_unlock(&mutex)!=0) failed=1;
    if(pthread_mutex_destroy(&mutex)!=0) failed=1;
    if(!failed && puts("example24: trylock=busy")==EOF) failed=1;
    return failed;
}
