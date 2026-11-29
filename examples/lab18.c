/* A local token demonstrates semaphore operations without solving a queue.
 * Change the initial count to 1; reason about the remaining token. */
#include <errno.h>
#include <semaphore.h>
#include <stdio.h>

int main(void)
{
    sem_t token;
    if (sem_init(&token, 0, 0) == -1) { perror("sem_init"); return 1; }
    if (sem_post(&token) == -1) { perror("sem_post"); sem_destroy(&token); return 1; }
    int status;
    do { status = sem_wait(&token); } while (status == -1 && errno == EINTR);
    int destroyed = sem_destroy(&token);
    if (status == -1 || destroyed == -1) { fputs("semaphore failure\n", stderr); return 1; }
    puts("semaphore token consumed");
    return 0;
}
