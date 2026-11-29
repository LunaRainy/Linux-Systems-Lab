#ifndef LSL_LAB11_H
#define LSL_LAB11_H
#include <stddef.h>
#include <sys/types.h>
/* All descriptors passed to workers are borrowed until fork; each process then owns its copy. */
struct lab11_options { size_t children; const char *output_path; size_t fail_fork_at; };
struct lab11_child_result { pid_t pid; pid_t ppid; int before; int after; };
/* Return 0 on success, -1 with errno on failure; caller owns results[children]. */
int lab11_run(const struct lab11_options *options, struct lab11_child_result *results);

#endif
