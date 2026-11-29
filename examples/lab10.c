#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(void) {
    char directory[] = "/tmp/lsl10-XXXXXX";
    if (mkdtemp(directory) == NULL) { perror("mkdtemp"); return 1; }
    char oldname[128], newname[128];
    int failed = snprintf(oldname, sizeof oldname, "%s/old", directory) < 0;
    failed |= snprintf(newname, sizeof newname, "%s/new", directory) < 0;
    FILE *stream = fopen(oldname, "wb");
    if (stream == NULL) failed = 1;
    else {
        if (fputs("sample", stream) == EOF) failed = 1;
        if (fclose(stream) != 0) failed = 1;
    }
    if (!failed && rename(oldname, newname) != 0) { perror("rename"); failed = 1; }
    if (!failed && puts("example10: name changed; durability NOT tested") == EOF) failed = 1;
    if (unlink(failed ? oldname : newname) != 0) failed = 1;
    if (rmdir(directory) != 0) failed = 1;
    return failed;
}
