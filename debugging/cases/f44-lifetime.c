/* INTENTIONALLY DEFECTIVE isolated teaching case f44-lifetime. */
#include <pthread.h>
#include <semaphore.h>
#include <stdlib.h>
#include <stdio.h>
#include <errno.h>
static sem_t gate;
static void *run(void *argument){while(sem_wait(&gate)<0)if(errno!=EINTR)return argument;int *value=argument;printf("value=%d\n",*value);return NULL;}
int main(void){int *value=malloc(sizeof *value);if(value==NULL)return 1;*value=7;if(sem_init(&gate,0,0)<0){free(value);return 1;}pthread_t thread;if(pthread_create(&thread,NULL,run,value)!=0){free(value);sem_destroy(&gate);return 1;}free(value);if(sem_post(&gate)<0)return 1;if(pthread_join(thread,NULL)!=0 || sem_destroy(&gate)<0)return 1;return 0;}
