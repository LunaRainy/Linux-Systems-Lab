/* INTENTIONALLY DEFECTIVE isolated teaching case f44-condition. */
#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>
#include <errno.h>
static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t changed=PTHREAD_COND_INITIALIZER;
static sem_t waiting;static int ready,consumed;
static void *consumer(void *unused){(void)unused;if(pthread_mutex_lock(&lock)!=0)return &ready;if(!ready){if(sem_post(&waiting)<0)return &ready;if(pthread_cond_wait(&changed,&lock)!=0)return &ready;}consumed=1;if(pthread_mutex_unlock(&lock)!=0)return &ready;return NULL;}
int main(void){pthread_t thread;if(sem_init(&waiting,0,0)<0)return 1;if(pthread_create(&thread,NULL,consumer,NULL)!=0)return 1;while(sem_wait(&waiting)<0)if(errno!=EINTR)return 1;if(pthread_mutex_lock(&lock)!=0)return 1;if(pthread_cond_signal(&changed)!=0 || pthread_mutex_unlock(&lock)!=0)return 1;void *status=NULL;if(pthread_join(thread,&status)!=0 || status!=NULL)return 1;int failed=printf("OBSERVATION: ready=%d consumed=%d\n",ready,consumed)<0;if(sem_destroy(&waiting)<0 || pthread_cond_destroy(&changed)!=0 || pthread_mutex_destroy(&lock)!=0)failed=1;return failed;}
