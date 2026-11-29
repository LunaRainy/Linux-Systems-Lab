#include <stdio.h>
#include <time.h>
#include <stdint.h>
#include <inttypes.h>
int main(void) { struct timespec begin,end; if(clock_gettime(CLOCK_MONOTONIC,&begin)<0)return 1; volatile uint64_t checksum=0; for(unsigned i=0;i<10000;i++) checksum+=i%251; if(clock_gettime(CLOCK_MONOTONIC,&end)<0)return 1; int64_t ns=(int64_t)(end.tv_sec-begin.tv_sec)*1000000000+(end.tv_nsec-begin.tv_nsec); return printf("example45: checksum=%"PRIu64" elapsed_ns=%"PRId64"\n",checksum,ns)<0 ? 1:0; }
