/* Observe real monotonic ordering, not fabricated performance data. */
#include <stdio.h>
#include <time.h>
int main(void){
    struct timespec before,after;
    if(clock_gettime(CLOCK_MONOTONIC,&before)==-1 || clock_gettime(CLOCK_MONOTONIC,&after)==-1){perror("clock_gettime");return 1;}
    if(after.tv_sec<before.tv_sec || (after.tv_sec==before.tv_sec && after.tv_nsec<before.tv_nsec))return 1;
    puts("monotonic delta nonnegative");return 0;
}
