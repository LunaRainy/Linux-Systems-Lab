#include "lab.h"
#include <errno.h>

/* TODO(LAB-32): Define independent bounded parser state and lifecycle. */
struct lab32_parser *lab32_parser_create(void)
{
    errno = ENOSYS;
    return NULL;
}

int lab32_parser_init(struct lab32_parser *parser)
{
    (void)parser;
    errno = ENOSYS;
    return -1;
}

void lab32_parser_destroy(struct lab32_parser *parser)
{
    (void)parser;
    /* The untouched create stub never allocated or transferred resources. */
    errno = ENOSYS;
}

int lab32_feed(struct lab32_parser *parser, const unsigned char *input, size_t length,
               lab32_emit_fn emit, void *context)
{
    (void)parser; (void)input; (void)length; (void)emit; (void)context;
    /* TODO(LAB-32): Consume fragmented/combined frames without retaining input. */
    errno = ENOSYS;
    return -1;
}

int lab32_finish(const struct lab32_parser *parser)
{
    (void)parser;
    /* TODO(LAB-32): Distinguish clean boundary from partial header/body. */
    errno = ENOSYS;
    return -1;
}
