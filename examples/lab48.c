/* An expired monotonic condition deadline, not a scheduler solution. */
#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <time.h>
int main(void){
    pthread_mutex_t mutex=PTHREAD_MUTEX_INITIALIZER;
    pthread_condattr_t attr;pthread_cond_t changed;
    int status=pthread_condattr_init(&attr);
    if(status!=0){pthread_mutex_destroy(&mutex);return 1;}
    status=pthread_condattr_setclock(&attr,CLOCK_MONOTONIC);
    if(status!=0){pthread_condattr_destroy(&attr);pthread_mutex_destroy(&mutex);return 1;}
    status=pthread_cond_init(&changed,&attr);
    int attr_status=pthread_condattr_destroy(&attr);
    if(status!=0){pthread_mutex_destroy(&mutex);return 1;}
    int result=1;
    if(attr_status!=0 || pthread_mutex_lock(&mutex)!=0)goto done;
    const struct timespec expired={.tv_sec=0,.tv_nsec=0};
    do{status=pthread_cond_timedwait(&changed,&mutex,&expired);}while(status==0);
    int unlocked=pthread_mutex_unlock(&mutex);
    if(status==ETIMEDOUT && unlocked==0){puts("deadline expired cooperatively");result=0;}
done:
    if(pthread_cond_destroy(&changed)!=0)result=1;
    if(pthread_mutex_destroy(&mutex)!=0)result=1;
    return result;
}
