#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t changed=PTHREAD_COND_INITIALIZER;
static int ready;
static void check(int error) { if(error) { fprintf(stderr,"pthread: %s\n",strerror(error)); exit(1); } }
static void *notify(void *unused) {
    (void)unused; check(pthread_mutex_lock(&lock)); ready=1;
    check(pthread_cond_signal(&changed)); check(pthread_mutex_unlock(&lock)); return NULL;
}
int main(void) {
    pthread_t worker; check(pthread_create(&worker,NULL,notify,NULL));
    check(pthread_mutex_lock(&lock));
    while(!ready) check(pthread_cond_wait(&changed,&lock));
    check(pthread_mutex_unlock(&lock)); check(pthread_join(worker,NULL));
    check(pthread_cond_destroy(&changed)); check(pthread_mutex_destroy(&lock));
    return puts("example23: predicate observed") == EOF ? 1 : 0;
}
