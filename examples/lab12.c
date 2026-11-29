#include <stdio.h>
#include <unistd.h>
int main(void)
{
    execl("/bin/echo", "echo", "image-replaced", (char *)NULL);
    perror("execl");
    return 127;
}
