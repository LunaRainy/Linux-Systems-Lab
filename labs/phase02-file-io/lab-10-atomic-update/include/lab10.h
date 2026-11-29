#ifndef LSL_LAB10_H
#define LSL_LAB10_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
enum lab10_stage { LAB10_WRITTEN,LAB10_FILE_SYNCED,LAB10_RENAMED,LAB10_DIR_SYNCED };
enum lab10_outcome { LAB10_UNCHANGED,LAB10_REPLACED,LAB10_DIRECTORY_SYNCED };
struct lab10_update_result { enum lab10_outcome outcome; };
/* Hook/context borrowed until update returns. Hook executes in the calling
 * thread after a stage, returns 0 or -1/errno. NULL hook disables checkpoints.
 * Hook must not modify input/target, close owned update fd or retain context. */
typedef int (*lab10_checkpoint)(enum lab10_stage stage,void *context);
/* Borrow input/target/hook/context/out. Caller initializes out->outcome to
 * UNCHANGED. Own temp fd/file, input fd and directory fd; close on every path.
 * 0=updated+synced; -1/errno=error. Unlike ordinary result APIs, outcome remains
 * meaningful on failure: REPLACED means rename already committed the name;
 * it does not claim rollback or verified hardware power-loss durability. */
int lab10_update(const char *input,const char *target,lab10_checkpoint hook,void *context,struct lab10_update_result *out);
/* Borrow directory. Remove only same-UID .lsl-update- regular files without
 * following symlinks; 0 and count on success, -1/errno on error. A partial cleanup
 * may already have removed owned files; no unrelated path is authorized. */
int lab10_cleanup(const char *directory,size_t *removed);

#endif
