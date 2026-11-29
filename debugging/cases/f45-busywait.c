/* INTENTIONALLY DEFECTIVE isolated teaching case f45-busywait. */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
static atomic_int ready;static unsigned spins;
static void *run(void *unused){(void)unused;while(!atomic_load_explicit(&ready,memory_order_acquire) && spins<10000000)++spins;return NULL;}
int main(void){atomic_init(&ready,0);pthread_t thread;if(pthread_create(&thread,NULL,run,NULL)!=0)return 1;volatile unsigned checksum=0;for(unsigned i=0;i<1000000;i++)checksum+=i%251;atomic_store_explicit(&ready,1,memory_order_release);if(pthread_join(thread,NULL)!=0)return 1;return printf("OBSERVATION: spins=%u checksum=%u\n",spins,checksum)<0 ? 1:0;}
