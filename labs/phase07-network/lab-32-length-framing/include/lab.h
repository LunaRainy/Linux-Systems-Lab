#ifndef LSL_LAB32_H
#define LSL_LAB32_H
#include <stddef.h>
#include <stdint.h>
struct lab32_parser;
/* Parser owns at most one 65536-byte frame; input is borrowed only during feed. */
typedef int (*lab32_emit_fn)(const unsigned char *payload, size_t length, void *context);
int lab32_feed(struct lab32_parser *parser, const unsigned char *input, size_t length,
               lab32_emit_fn emit, void *context);
/* Return 0 only at a clean frame boundary, -1 for truncated input. */
int lab32_finish(const struct lab32_parser *parser);

#endif
