#ifndef LSL_LAB32_H
#define LSL_LAB32_H
#include <stddef.h>
#include <stdint.h>
struct lab32_parser;
/* Owned opaque parser, already in clean initial state; NULL/errno failure.
 * At most one 65536-byte frame payload is retained per parser. */
struct lab32_parser *lab32_parser_create(void);
/* Reset an existing owned parser, discarding partial input/error state without
 * emitting it; 0 success, -1/errno. Not an initializer for arbitrary storage.
 * NULL is invalid. Do not call concurrently with feed/finish or from emit. */
int lab32_parser_init(struct lab32_parser *parser);
/* Consume owned parser and pending payload; NULL allowed. */
void lab32_parser_destroy(struct lab32_parser *parser);
/* Parser owns its retained frame; input is borrowed only during feed. Payload
 * passed to emit is borrowed only until emit returns; copy before retaining.
 * Empty payload is legal and its pointer may be NULL. No callback re-entry or
 * concurrent operations on one parser. Separate parsers have independent state. */
typedef int (*lab32_emit_fn)(const unsigned char *payload, size_t length, void *context);
/* 0 consumes all input; -1/errno for input/callback error, requiring init before
 * reuse. NULL input valid only for length0; emit/context remain caller-owned.
 * EINVAL=bad arguments, EMSGSIZE=body>65536, callback error is propagated. */
int lab32_feed(struct lab32_parser *parser, const unsigned char *input, size_t length,
               lab32_emit_fn emit, void *context);
/* Return 0 only at a clean frame boundary, -1/EBADMSG for truncated input;
 * -1/EINVAL for NULL parser. Do not synthesize or emit an incomplete frame. */
int lab32_finish(const struct lab32_parser *parser);

#endif
