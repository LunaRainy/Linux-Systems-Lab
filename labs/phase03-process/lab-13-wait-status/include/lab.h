#ifndef LSL_LAB13_H
#define LSL_LAB13_H
#include <stddef.h>
#include <sys/types.h>
enum lab13_kind { LAB13_EXIT, LAB13_SIGNAL };
struct lab13_request { enum lab13_kind kind; int value; };
struct lab13_result { pid_t pid; enum lab13_kind kind; int value; };
/* req/result are borrowed. Return 0 or -1 with errno; always reap a created child. */
int lab13_collect(const struct lab13_request *request, struct lab13_result *result);

#endif
