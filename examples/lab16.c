/* One process observes pipe EOF, not the two-process transfer assignment.
 * Observe that no data is needed for EOF after every writer is closed. */
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    int fd[2];
    char byte;
    if (pipe(fd) == -1) { perror("pipe"); return 1; }
    if (close(fd[1]) == -1) { perror("close writer"); close(fd[0]); return 1; }
    ssize_t count = read(fd[0], &byte, 1);
    int closed = close(fd[0]);
    if (count != 0 || closed == -1) { fputs("expected EOF\n", stderr); return 1; }
    puts("pipe EOF observed");
    return 0;
}
