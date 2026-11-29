/* INTENTIONALLY DEFECTIVE isolated teaching case f45-allocation. */
#include <stdlib.h>
#include <stdio.h>
int main(void){unsigned checksum=0;for(unsigned i=0;i<10000;i++){unsigned *value=malloc(sizeof *value);if(value==NULL)return 1;*value=i%251;checksum+=*value;free(value);}return printf("OBSERVATION: checksum=%u allocations=10000\n",checksum)<0 ? 1:0;}
