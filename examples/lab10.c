#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <unistd.h>
int main(void) {
    char directory[] = "/tmp/lsl10-XXXXXX";
    if (mkdtemp(directory) == NULL) { perror("mkdtemp"); return 1; }
    char oldname[128], newname[128];
    int oldlength = snprintf(oldname, sizeof oldname, "%s/old", directory);
    int newlength = snprintf(newname, sizeof newname, "%s/new", directory);
    if (oldlength < 0 || (size_t)oldlength >= sizeof oldname ||
        newlength < 0 || (size_t)newlength >= sizeof newname) {
        fputs("temporary path does not fit\n", stderr);
        (void)rmdir(directory);
        return 1;
    }
    int failed = 0;
    FILE *stream = fopen(oldname, "wb");
    if (stream == NULL) failed = 1;
    else {
        if (fputs("sample", stream) == EOF) failed = 1;
        if (fclose(stream) != 0) failed = 1;
    }
    if (!failed && rename(oldname, newname) != 0) { perror("rename"); failed = 1; }
    if (!failed && puts("example10: name changed; durability NOT tested") == EOF) failed = 1;
    if (fflush(stdout) != 0) { perror("stdout"); failed = 1; }
    /* Output failure after rename must still clean the renamed resource. */
    if (unlink(oldname) != 0 && errno != ENOENT) failed = 1;
    if (unlink(newname) != 0 && errno != ENOENT) failed = 1;
    if (rmdir(directory) != 0) failed = 1;
    return failed;
}
