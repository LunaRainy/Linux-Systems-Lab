#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
int main(void)
{
    uint32_t encoded = htonl(3);
    unsigned char bytes[4];
    memcpy(bytes, &encoded, sizeof bytes);
    if (ntohl(encoded) != 3) return 1;
    return printf("header=%02x%02x%02x%02x\n", bytes[0], bytes[1], bytes[2], bytes[3]) < 0 ? 1 : 0;
}
