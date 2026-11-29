#include <stdio.h>
int lsl_initialized = 19;
unsigned char lsl_zero[8192];
const char lsl_message[] = "ELF fixture";
int main(void)
{
    return printf("%s %d %u\n", lsl_message, lsl_initialized,
                  (unsigned)lsl_zero[0]) < 0 ? 1 : 0;
}
