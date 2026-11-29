#include <stdio.h>
static int double_value(int value) { return value*2; }
int main(void) { int input=6; int result=double_value(input); return printf("example41: result=%d\n",result)<0 ? 1:0; }
