#include <errno.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
int main(void)
{
    pid_t child = fork();
    if (child == -1) { perror("fork"); return 1; }
    if (child == 0) _exit(7);
    int status;
    pid_t got;
    do { got = waitpid(child, &status, 0); } while (got == -1 && errno == EINTR);
    if (got == -1) { perror("waitpid"); return 1; }
    if (!WIFEXITED(status)) { fputs("unexpected termination\n", stderr); return 1; }
    return printf("child_exit=%d\n", WEXITSTATUS(status)) < 0 ? 1 : 0;
}
