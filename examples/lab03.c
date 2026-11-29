#include <stdio.h>

struct reading { int count; int sum; };

static int total(const struct reading *reading)
{
    return reading->sum;
}

int main(void)
{
    const struct reading reading = { 3, 18 };
    return printf("items=%d total=%d\n", reading.count, total(&reading)) < 0 ? 1 : 0;
}
