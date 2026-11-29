#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
int main(void)
{
    const uint32_t host = UINT32_C(0x12345678);
    uint32_t network = htonl(host);
    unsigned char bytes[4];
    memcpy(bytes,&network,sizeof bytes);
    if (ntohl(network)!=host || bytes[0]!=0x12 || bytes[1]!=0x34 || bytes[2]!=0x56 || bytes[3]!=0x78) return 1;
    return puts("network-bytes=12 34 56 78") == EOF ? 1 : 0;
}
