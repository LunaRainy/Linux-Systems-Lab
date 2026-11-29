#include <stdio.h>
#include <stdlib.h>
struct task { int (*run)(void *); void (*dispose)(void *); void *argument; };
static int print_value(void *argument) {
    const unsigned *value=argument;
    return printf("example25: owned task=%u\n", *value*2U) < 0 ? 1 : 0;
}
int main(void) {
    unsigned *value=malloc(sizeof *value);
    if(value==NULL) { perror("malloc"); return 1; }
    *value=21;
    struct task task={print_value,free,value};
    int failed=task.run(task.argument);
    task.dispose(task.argument);
    return failed;
}
