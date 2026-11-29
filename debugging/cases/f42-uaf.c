/* INTENTIONALLY DEFECTIVE isolated teaching case f42-uaf. */
#include <stdio.h>
#include <stdlib.h>
int main(void) { int *value=malloc(sizeof *value); if(value==NULL)return 1; *value=42; free(value); return printf("value=%d\n",*value)<0 ? 1:0; }
