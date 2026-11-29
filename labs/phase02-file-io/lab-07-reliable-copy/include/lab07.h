#ifndef LSL_LAB07_H
#define LSL_LAB07_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
struct lab07_options { size_t buffer_size; int force; };
struct lab07_result { uint64_t bytes_copied; int created_new_target; };
/* Borrow paths/options/out; own all opened fd, allocation and new partial file.
 * buffer_size 1..1048576, force 0/1. 0=complete after checked close, -1/errno
 * preserves out. EEXIST=unapproved overwrite; EINVAL=invalid options/same inode.
 * Compare opened objects before truncation. On failure remove only this call's
 * newly created incomplete target. Forced overwrite does not promise rollback. */
int lab07_copy(const char *source,const char *destination,const struct lab07_options *options,struct lab07_result *out);

#endif
