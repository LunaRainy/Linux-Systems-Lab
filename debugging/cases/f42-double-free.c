/* INTENTIONALLY DEFECTIVE isolated teaching case f42-double-free. */
#include <stdlib.h>
static void finish(void *memory) { free(memory); }
int main(void) { void *memory=malloc(32); if(memory==NULL)return 1; finish(memory); free(memory); return 0; }
