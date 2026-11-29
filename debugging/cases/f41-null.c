/* INTENTIONALLY DEFECTIVE isolated teaching case f41-null. */
#include <stdio.h>
int main(void) { volatile int *value=NULL; return printf("value=%d\n",*value)<0 ? 1:0; }
