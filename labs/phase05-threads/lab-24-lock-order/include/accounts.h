#ifndef LSL_ACCOUNTS_H
#define LSL_ACCOUNTS_H
#include <pthread.h>
#include <stdint.h>
#include <stddef.h>
struct lab24_account { pthread_mutex_t mutex; uint64_t balance; };
struct lab24_accounts { struct lab24_account item[2]; };
/* Caller owns storage. init creates mutexes and sets both balances; -1/errno. */
int lab24_init(struct lab24_accounts *accounts, uint64_t balance);
/* Borrow initialized accounts; lock by stable account index. 0=done, -1/errno.
 * Invalid index/same account/zero amount: EINVAL. Insufficient funds: EAGAIN.
 * Any failure preserves balances. Never overflow destination uint64_t. */
int lab24_transfer(struct lab24_accounts *accounts, size_t from, size_t to, uint64_t amount);
/* Only after joining all users; release mutex resources. Return 0 or -1/errno. */
int lab24_destroy(struct lab24_accounts *accounts);
#endif
