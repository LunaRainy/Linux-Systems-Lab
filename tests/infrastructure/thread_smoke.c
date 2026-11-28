#include <pthread.h>
#include <stdio.h>
static void *worker(void *arg) { int *value = arg; *value = 42; return NULL; }
int main(void) {
    int value = 0;
    pthread_t thread;
    int error = pthread_create(&thread, NULL, worker, &value);
    if (error != 0) { fprintf(stderr, "pthread_create: %d\n", error); return 1; }
    error = pthread_join(thread, NULL);
    if (error != 0 || value != 42) { fprintf(stderr, "join/result failure\n"); return 1; }
    puts("thread lifecycle OK");
    return 0;
}
