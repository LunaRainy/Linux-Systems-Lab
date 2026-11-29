#include <pthread.h>
#include <stdio.h>
#include <string.h>
static void *work(void *argument)
{
    int *borrowed = argument;
    *borrowed = 7;
    return NULL;
}
int main(void)
{
    int value = 0;
    pthread_t thread;
    int error = pthread_create(&thread, NULL, work, &value);
    if (error != 0) { fprintf(stderr, "create: %s\n", strerror(error)); return 1; }
    error = pthread_join(thread, NULL);
    if (error != 0) { fprintf(stderr, "join: %s\n", strerror(error)); return 1; }
    return printf("example21: joined value=%d\n", value) < 0 ? 1 : 0;
}
