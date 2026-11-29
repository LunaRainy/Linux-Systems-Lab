/* INTENTIONALLY DEFECTIVE isolated teaching case f41-index. */
#include <stdio.h>
int main(void) { int values[4]={10,20,30,40}; volatile unsigned index=4; return printf("value=%d\n",values[index])<0 ? 1:0; }
