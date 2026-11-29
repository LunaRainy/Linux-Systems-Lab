/* Deliberately faulty isolated teaching parser; all buffers and input are bounded. */
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
int main(void)
{
    unsigned char buffer[32] = {0};
    ssize_t got = read(STDIN_FILENO,buffer,sizeof buffer);
    if (got < 4) { fputs("incomplete request\n",stderr); return 2; }
    uint32_t network;
    memcpy(&network,buffer,4);
    uint32_t length = ntohl(network);
    if (length > sizeof buffer-4 || (size_t)got != 4+(size_t)length) {
        fputs("unexpected frame boundary\n",stderr); return 2;
    }
    return printf("accepted=%u\n",length) < 0 ? 1 : 0;
}
