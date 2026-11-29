/* INTENTIONALLY DEFECTIVE isolated teaching case f41-argument. */
#include <stdio.h>
struct options { int first; int second; int third; };
static int evaluate(const struct options *options) { return options->first+options->third; }
int main(void) { int input=7; return printf("value=%d\n",evaluate((const struct options *)&input))<0 ? 1:0; }
