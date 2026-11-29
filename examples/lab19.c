/* Synchronous raise shows a minimal handler; no service event loop solution.
 * printf stays in ordinary flow. This flag is not a thread synchronization API. */
#include <signal.h>
#include <stdio.h>

static volatile sig_atomic_t observed;
static void mark_signal(int number) { (void)number; observed = 1; }

int main(void)
{
    struct sigaction action = {0};
    action.sa_handler = mark_signal;
    if (sigemptyset(&action.sa_mask) == -1 || sigaction(SIGUSR1, &action, NULL) == -1) {
        perror("sigaction"); return 1;
    }
    if (raise(SIGUSR1) != 0) { fputs("raise failed\n", stderr); return 1; }
    if (!observed) return 1;
    puts("signal observed");
    return 0;
}
