/* INTENTIONALLY DEFECTIVE isolated teaching case f42-leak. */
#include <stdio.h>
#include <stdlib.h>
static int work(void) { unsigned char *memory=malloc(65536); if(memory==NULL)return 1; memory[0]=7; return printf("allocated=%p observed=%u\n",(void*)memory,(unsigned)memory[0])<0 ? 1:0; }
int main(void) { return work(); }
