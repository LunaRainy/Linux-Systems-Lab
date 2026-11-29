#include <stdio.h>

#ifndef LSL_FACTOR
#define LSL_FACTOR 4
#endif

static int square(int value)
{
    return value * value;
}

int main(void)
{
    return printf("macro=%d square=%d\n", LSL_FACTOR,
                  square(LSL_FACTOR)) < 0 ? 1 : 0;
}
