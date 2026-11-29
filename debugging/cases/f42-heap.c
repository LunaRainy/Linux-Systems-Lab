/* INTENTIONALLY DEFECTIVE isolated teaching case f42-heap. */
#include <stdlib.h>
int main(void) { unsigned char *data=malloc(8); if(data==NULL)return 1; volatile unsigned index=8; data[index]=1; free(data); return 0; }
