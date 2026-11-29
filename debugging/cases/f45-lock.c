/* INTENTIONALLY DEFECTIVE isolated teaching case f45-lock. */
#include <pthread.h>
#include <stdio.h>
static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;static unsigned total;
static void *run(void *unused){(void)unused;for(unsigned i=0;i<100000;i++){if(pthread_mutex_lock(&lock)!=0)return &total;++total;if(pthread_mutex_unlock(&lock)!=0)return &total;}return NULL;}
int main(void){pthread_t threads[2];for(unsigned i=0;i<2;i++)if(pthread_create(&threads[i],NULL,run,NULL)!=0)return 1;for(unsigned i=0;i<2;i++){void *status=NULL;if(pthread_join(threads[i],&status)!=0 || status!=NULL)return 1;}if(pthread_mutex_destroy(&lock)!=0)return 1;return printf("OBSERVATION: total=%u per-item-lock\n",total)<0 ? 1:0;}
