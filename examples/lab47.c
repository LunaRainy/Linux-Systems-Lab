/* Read one known network header; not a streaming parser. */
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
int main(void){
    const unsigned char header[4]={0,0,0,5};uint32_t value;
    memcpy(&value,header,sizeof value);
    printf("frame body bytes=%u\n",(unsigned)ntohl(value));return 0;
}
