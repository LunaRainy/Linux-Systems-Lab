#include <errno.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
int main(void)
{
    int channel[2];
    if (pipe(channel) == -1) { perror("pipe"); return 1; }
    pid_t child = fork();
    if (child == -1) { perror("fork"); close(channel[0]); close(channel[1]); return 1; }
    if (child == 0) {
        if (close(channel[1]) == -1) _exit(1);
        char token;
        ssize_t n;
        do { n = read(channel[0], &token, 1); } while (n == -1 && errno == EINTR);
        if (close(channel[0]) == -1 || n != 1) _exit(1);
        const char message[] = "child-ready\n";
        _exit(write(STDOUT_FILENO, message, sizeof message - 1) == (ssize_t)(sizeof message - 1) ? 0 : 1);
    }
    int failed = close(channel[0]) == -1;
    char token = 'x';
    ssize_t n;
    do { n = write(channel[1], &token, 1); } while (n == -1 && errno == EINTR);
    if (n != 1) failed = 1;
    if (close(channel[1]) == -1) failed = 1;
    int status;
    pid_t result;
    do { result = waitpid(child, &status, 0); } while (result == -1 && errno == EINTR);
    return failed || result == -1 || !WIFEXITED(status) || WEXITSTATUS(status) != 0;
}
