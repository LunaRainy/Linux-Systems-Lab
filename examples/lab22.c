#include <stdatomic.h>
#include <stdio.h>
int main(void)
{
    atomic_int value;
    atomic_init(&value, 3);
    int expected = 3;
    int exchanged = atomic_compare_exchange_strong(&value, &expected, 9);
    return printf("example22: exchanged=%d value=%d\n", exchanged,
                  atomic_load(&value)) < 0 ? 1 : 0;
}
