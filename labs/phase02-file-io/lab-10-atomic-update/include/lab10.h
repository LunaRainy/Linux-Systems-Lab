#ifndef LAB10_H
#define LAB10_H
/* CLI exit contract: 0 success, 1 system failure, 2 usage, 77 untouched stub.
 * Functions borrow caller-owned input paths. Any opened fd, directory stream,
 * allocated buffer or temporary file belongs to the acquiring module; release
 * it on every path. stdout/stderr are borrowed and must not be closed. */
enum { LSL_NOT_IMPLEMENTED = 77 };
/* TODO(LAB-10): Define module interfaces after designing resource ownership. */
#endif
