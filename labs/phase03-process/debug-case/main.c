/* Deliberately faulty teaching program: isolated from normal examples and tests. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
int main(void)
{
    pid_t child = fork();
    if (child == -1) { perror("fork"); return 1; }
    if (child == 0) _exit(0);
    siginfo_t event;
    int result;
    do { result = waitid(P_PID, (id_t)child, &event, WEXITED | WNOWAIT); }
    while (result == -1 && errno == EINTR);
    if (result == -1) { perror("waitid"); return 1; }
    printf("inspect_parent=%ld child=%ld; exits after at most 2 seconds\n", (long)getpid(), (long)child);
    fflush(stdout);
    struct pollfd input = { STDIN_FILENO, POLLIN, 0 };
    if (poll(&input, 1, 2000) == -1 && errno != EINTR) { perror("poll"); return 1; }
    /* The observation window intentionally keeps a lifecycle defect visible. */
    return 0;
}
