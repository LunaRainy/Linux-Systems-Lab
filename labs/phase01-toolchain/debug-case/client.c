#include <stdio.h>
const char *phase01_greeting(void);
int main(void)
{
    return puts(phase01_greeting()) == EOF ? 1 : 0;
}
