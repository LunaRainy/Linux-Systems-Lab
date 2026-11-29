/* A single process maps one POSIX object; no cross-process protocol solution.
 * Change the stored byte and predict the output before running. */
#include <fcntl.h>
#include <stdio.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void)
{
    char name[64];
    int length = snprintf(name, sizeof name, "/lsl-example17-%ld", (long)getpid());
    if (length < 0 || (size_t)length >= sizeof name) return 1;
    int fd = shm_open(name, O_CREAT | O_EXCL | O_RDWR, 0600);
    if (fd == -1) { perror("shm_open"); return 1; }
    int result = 1;
    if (ftruncate(fd, 1) == -1) { perror("ftruncate"); goto done; }
    unsigned char *byte = mmap(NULL, 1, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (byte == MAP_FAILED) { perror("mmap"); goto done; }
    *byte = 42;
    printf("shared byte=%u\n", (unsigned)*byte);
    result = munmap(byte, 1) == -1 ? 1 : 0;
done:
    if (close(fd) == -1) result = 1;
    if (shm_unlink(name) == -1) result = 1;
    return result;
}
