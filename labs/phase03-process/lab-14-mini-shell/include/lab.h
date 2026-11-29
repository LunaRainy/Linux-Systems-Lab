#ifndef LSL_LAB14_H
#define LSL_LAB14_H
#include <stddef.h>
#include <sys/types.h>
/* Shell owns parsed jobs and all spawned child PIDs; argv strings outlive fork setup. */
struct lab14_shell;
/* Process a bounded input stream. Return final mapped foreground/builtin status. */
int lab14_run(int input_fd, int batch_mode);
/* No system() or popen(): child creation, redirection and waiting are the exercise. */

#endif
