/* INTENTIONALLY DEFECTIVE isolated teaching case f45-cpu. */
#include <stdio.h>
static unsigned fibonacci(unsigned n){return n<2?n:fibonacci(n-1)+fibonacci(n-2);}
int main(void){volatile unsigned n=32;return printf("OBSERVATION: fibonacci=%u\n",fibonacci(n))<0 ? 1:0;}
