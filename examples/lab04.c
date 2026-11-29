#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    void *handle = dlopen("libm.so.6", RTLD_NOW | RTLD_LOCAL);
    if (handle == NULL) {
        fprintf(stderr, "dlopen: %s\n", dlerror());
        return 1;
    }
    dlerror();
    void *symbol = dlsym(handle, "cos");
    const char *error = dlerror();
    if (error != NULL) {
        fprintf(stderr, "dlsym: %s\n", error);
        (void)dlclose(handle);
        return 1;
    }
    double (*cosine)(double) = NULL;
    _Static_assert(sizeof cosine == sizeof symbol,
                   "This Linux x86-64 example requires equal pointer sizes");
    memcpy(&cosine, &symbol, sizeof cosine);
    int failed = printf("dynamic cos(0)=%.0f\n", cosine(0.0)) < 0;
    if (dlclose(handle) != 0) {
        fprintf(stderr, "dlclose: %s\n", dlerror());
        failed = 1;
    }
    return failed;
}
