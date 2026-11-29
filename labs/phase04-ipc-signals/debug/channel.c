/* Intentional bounded-training fault, excluded from normal example targets.
 * Investigate the blocked operation and descriptor state before editing. */
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    int channel[2];
    char byte;
    if (pipe(channel) == -1) { perror("pipe"); return 1; }
    if (write(channel[1], "x", 1) != 1) { close(channel[0]); close(channel[1]); return 1; }
    while (read(channel[0], &byte, 1) > 0) { }
    if (close(channel[0]) == -1 || close(channel[1]) == -1) return 1;
    return 0;
}
