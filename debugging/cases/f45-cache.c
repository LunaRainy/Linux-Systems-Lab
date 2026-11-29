/* INTENTIONALLY DEFECTIVE isolated teaching case f45-cache. */
#include <stdlib.h>
#include <stdio.h>
#include <stdint.h>
int main(void){size_t side=1024;uint32_t *matrix=calloc(side*side,sizeof *matrix);if(matrix==NULL)return 1;uint64_t checksum=0;for(size_t column=0;column<side;column++)for(size_t row=0;row<side;row++){size_t index=row*side+column;matrix[index]=(uint32_t)(index%251);checksum+=matrix[index];}free(matrix);return printf("OBSERVATION: checksum=%llu column-stride\n",(unsigned long long)checksum)<0 ? 1:0;}
