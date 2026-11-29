#include <errno.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
int main(void)
{
    pid_t child = fork();
    if (child == -1) { perror("fork"); return 1; }
    if (child == 0) _exit(3);
    siginfo_t info;
    int observed;
    do { observed = waitid(P_PID, (id_t)child, &info, WEXITED | WNOWAIT); }
    while (observed == -1 && errno == EINTR);
    int status;
    pid_t got;
    do { got = waitpid(child, &status, 0); } while (got == -1 && errno == EINTR);
    if (observed == -1 || got == -1) { perror("wait"); return 1; }
    if (info.si_pid != child || info.si_code != CLD_EXITED || info.si_status != 3 ||
        !WIFEXITED(status) || WEXITSTATUS(status) != 3) return 1;
    return puts("observed_then_reaped") == EOF ? 1 : 0;
}
