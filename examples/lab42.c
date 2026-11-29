#include <stdio.h>
#include <stdlib.h>
int main(void) { size_t count=8; unsigned char *bytes=calloc(count,sizeof *bytes); if(bytes==NULL){perror("calloc");return 1;} int failed=printf("example42: zero=%u\n",(unsigned)bytes[7])<0; free(bytes); return failed; }
