/* Single integer conversion only; no INI/CLI/log integration solution. */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
int main(void){
    char *end;errno=0;
    long workers=strtol("4",&end,10);
    if(errno!=0 || *end!='\0' || workers<1 || workers>32)return 1;
    printf("validated workers=%ld\n",workers);return 0;
}
