/* INTENTIONALLY DEFECTIVE isolated teaching case f43-zombie. */
#include <sys/wait.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
int main(void) { pid_t child=fork();if(child<0)return 1;if(child==0)_exit(0);siginfo_t information; if(waitid(P_PID,(id_t)child,&information,WEXITED|WNOWAIT)<0){waitpid(child,NULL,0);return 1;} char path[80];int n=snprintf(path,sizeof path,"/proc/%ld/stat",(long)child);if(n<0 || (size_t)n>=sizeof path){waitpid(child,NULL,0);return 1;}FILE *stream=fopen(path,"r");if(stream==NULL){waitpid(child,NULL,0);return 1;}long pid=0;char name[80],state=0;int fields=fscanf(stream,"%ld %79s %c",&pid,name,&state);int failed=fclose(stream)!=0;if(fields!=3 || state!='Z')failed=1; if(printf("OBSERVATION: child state=%c before owner cleanup\n",state)<0)failed=1;int status;pid_t result;do{result=waitpid(child,&status,0);}while(result<0 && errno==EINTR);if(result!=child)failed=1;return failed; }
