/* INTENTIONALLY DEFECTIVE isolated teaching case f42-integer. */
#include <limits.h>
#include <stdio.h>
int main(void) { volatile int value=INT_MAX; value=value+1; return printf("value=%d\n",value)<0 ? 1:0; }
