/* Intentional deterministic state-accounting fault; excluded from examples. */
#include <stdio.h>
enum state{PENDING,COMPLETED,TIMED_OUT};
struct request{enum state state;};
struct counters{unsigned accepted,completed,timed_out;};
static void deadline_event(struct request *request,struct counters *count){
    request->state=TIMED_OUT;++count->timed_out;
}
static void result_event(struct request *request,struct counters *count){
    request->state=COMPLETED;++count->completed;
}
int main(void){
    struct request request={.state=PENDING};
    struct counters count={.accepted=1};
    deadline_event(&request,&count);
    result_event(&request,&count);
    printf("{\"accepted\":%u,\"completed\":%u,\"timed_out\":%u}\n",count.accepted,count.completed,count.timed_out);
    return 0;
}
