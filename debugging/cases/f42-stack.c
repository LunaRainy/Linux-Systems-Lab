/* INTENTIONALLY DEFECTIVE isolated teaching case f42-stack. */
#include <stdio.h>
int main(void) { unsigned char data[8]={0}; volatile unsigned index=9; data[index]=42; return printf("value=%u\n",(unsigned)data[0])<0 ? 1:0; }
