#include "accounts.h"
#include <errno.h>
int lab24_init(struct lab24_accounts *accounts, uint64_t balance)
{ (void)accounts; (void)balance; /* TODO(LAB-24): Initialize with partial-failure cleanup. */ errno=ENOSYS; return -1; }
int lab24_transfer(struct lab24_accounts *accounts,size_t from,size_t to,uint64_t amount)
{ (void)accounts; (void)from; (void)to; (void)amount; /* TODO(LAB-24): Enforce global lock order and transfer invariant. */ errno=ENOSYS; return -1; }
int lab24_destroy(struct lab24_accounts *accounts)
{ (void)accounts; /* TODO(LAB-24): Destroy only after all users have exited. */ errno=ENOSYS; return -1; }
