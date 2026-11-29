/* INTENTIONALLY DEFECTIVE isolated teaching case f41-stack. */
#include <stdio.h>
static int recurse(unsigned depth) { volatile unsigned char padding[4096]; padding[depth%sizeof padding]=(unsigned char)depth; return recurse(depth+1)+padding[depth%sizeof padding]; }
int main(void) { return printf("result=%d\n",recurse(0))<0 ? 1:0; }
