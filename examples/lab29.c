#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
int main(void) {
    _Alignas(max_align_t) unsigned char storage[64] = {0};
    size_t alignment = _Alignof(max_align_t);
    return printf("example29: fundamental alignment=%zu satisfied=%d\n", alignment,
                  (uintptr_t)storage % alignment == 0) < 0 ? 1 : 0;
}
