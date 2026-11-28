#include "lsl_fault.h"
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void) {
    int descriptors[2];
    char buffer[8] = {0};
    assert(pipe(descriptors) == 0);
    lsl_fault short_write = {0, 1, 0, 2};
    assert(lsl_write(&short_write, descriptors[1], "abcd", 4) == 2);
    lsl_fault interrupt = {0, 1, EINTR, 0};
    assert(lsl_read(&interrupt, descriptors[0], buffer, 8) == -1 && errno == EINTR);
    lsl_fault short_read = {0, 1, 0, 1};
    assert(lsl_read(&short_read, descriptors[0], buffer, 8) == 1 && buffer[0] == 'a');
    assert(lsl_read(&short_read, descriptors[0], buffer, 8) == 1 && buffer[0] == 'b');
    lsl_fault again = {0, 1, EAGAIN, 0};
    assert(lsl_read(&again, descriptors[0], buffer, 8) == -1 && errno == EAGAIN);
    lsl_fault denied = {0, 1, EACCES, 0};
    assert(lsl_open(&denied, "/dev/null", O_RDONLY, 0) == -1 && errno == EACCES);
    int fd = lsl_open(NULL, "/dev/null", O_RDONLY, 0);
    assert(fd >= 0 && close(fd) == 0);
    lsl_fault exhausted = {0, 1, EMFILE, 0};
    assert(lsl_open(&exhausted, "/dev/null", O_RDONLY, 0) == -1 && errno == EMFILE);
    lsl_fault no_memory = {0, 1, ENOMEM, 0};
    assert(lsl_malloc(&no_memory, 8) == NULL && errno == ENOMEM);
    void *allocation = lsl_malloc(NULL, 16);
    assert(allocation != NULL); free(allocation);
    assert(close(descriptors[0]) == 0);
    assert(signal(SIGPIPE, SIG_IGN) != SIG_ERR);
    assert(lsl_write(NULL, descriptors[1], "x", 1) == -1 && errno == EPIPE);
    assert(close(descriptors[1]) == 0);
    assert(socketpair(AF_UNIX, SOCK_STREAM, 0, descriptors) == 0);
    assert(close(descriptors[1]) == 0);
    assert(lsl_read(NULL, descriptors[0], buffer, 8) == 0);
    assert(close(descriptors[0]) == 0);
    lsl_fault disabled = {0, 0, ENOMEM, 0};
    allocation = lsl_malloc(&disabled, 4); assert(allocation != NULL); free(allocation);
    return 0;
}
