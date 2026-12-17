#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
#define LOAN_DAYS 14
#define FINE_PER_DAY 10LL
#define BOOK_FILE "books.dat"
#define STUDENT_FILE "students.dat"
#define ISSUE_FILE "issues.dat"
#define TEMP_FILE "temp.dat"

typedef struct { int id; char bookName[50]; char authorName[50]; char date[12]; } Book;
typedef struct { int studentId; char sName[50]; char sClass[50]; int sRoll; } Student;
typedef struct { int bookId; int studentId; long long issueDate; long long dueDate; } Issue;

static void copy_text(char *d, size_t n, const char *s) { if (!n) return; if (!s) s=""; strncpy(d,s,n-1); d[n-1]='\0'; }
static int find_book(int id, Book *out) { Book b; FILE *f=fopen(BOOK_FILE,"rb"); if(!f)return 0; while(fread(&b,sizeof b,1,f)==1) if(b.id==id){if(out)*out=b;fclose(f);return 1;} fclose(f);return 0; }
static int student_exists(int id) { Student s; FILE *f=fopen(STUDENT_FILE,"rb"); if(!f)return 0; while(fread(&s,sizeof s,1,f)==1)if(s.studentId==id){fclose(f);return 1;} fclose(f);return 0; }
static int book_is_issued(int id) { Issue r; FILE *f=fopen(ISSUE_FILE,"rb"); if(!f)return 0; while(fread(&r,sizeof r,1,f)==1)if(r.bookId==id){fclose(f);return 1;} fclose(f);return 0; }
static long long late_days(long long due,long long now) { if(now<=due)return 0; return (now-due+86399LL)/86400LL; }
API int api_init(void){return 1;}
API int api_add_book(int id,const char *name,const char *author){Book b,x;FILE*f;if(id<=0||!name||!author||!*name||!*author)return 2;if(find_book(id,&x))return 3;memset(&b,0,sizeof b);b.id=id;copy_text(b.bookName,sizeof b.bookName,name);copy_text(b.authorName,sizeof b.authorName,author);{time_t n=time(NULL);struct tm*t=localtime(&n);if(!t)return -1;strftime(b.date,sizeof b.date,"%d/%m/%Y",t);}f=fopen(BOOK_FILE,"ab");if(!f)return -1;if(fwrite(&b,sizeof b,1,f)!=1){fclose(f);return -1;}fclose(f);return 1;}
API int api_book_count(void){Book b;int n=0;FILE*f=fopen(BOOK_FILE,"rb");if(!f)return 0;while(fread(&b,sizeof b,1,f)==1)n++;fclose(f);return n;}
API int api_get_book(int index,Book*out){Book b;int i=0;FILE*f;if(index<0||!out)return 0;f=fopen(BOOK_FILE,"rb");if(!f)return 0;while(fread(&b,sizeof b,1,f)==1){if(i++==index){*out=b;fclose(f);return 1;}}fclose(f);return 0;}
API int api_get_book_by_id(int id,Book*out){if(!out)return 0;return find_book(id,out);}
API int api_remove_book(int id){Book b;int found=0;FILE*f,*t;if(book_is_issued(id))return 3;f=fopen(BOOK_FILE,"rb");if(!f)return 0;t=fopen(TEMP_FILE,"wb");if(!t){fclose(f);return -1;}while(fread(&b,sizeof b,1,f)==1){if(b.id==id)found=1;else if(fwrite(&b,sizeof b,1,t)!=1){fclose(f);fclose(t);remove(TEMP_FILE);return -1;}}fclose(f);fclose(t);if(!found){remove(TEMP_FILE);return 0;}if(remove(BOOK_FILE)!=0||rename(TEMP_FILE,BOOK_FILE)!=0)return -1;return 1;}
API int api_register_student(const char*name,const char*cls,int roll,int*outId){Student s,x;int max=1000;FILE*f;if(!name||!cls||!*name||!*cls||!outId)return 2;f=fopen(STUDENT_FILE,"rb");if(f){while(fread(&x,sizeof x,1,f)==1)if(x.studentId>max)max=x.studentId;fclose(f);}memset(&s,0,sizeof s);s.studentId=max+1;copy_text(s.sName,sizeof s.sName,name);copy_text(s.sClass,sizeof s.sClass,cls);s.sRoll=roll;f=fopen(STUDENT_FILE,"ab");if(!f)return -1;if(fwrite(&s,sizeof s,1,f)!=1){fclose(f);return -1;}fclose(f);*outId=s.studentId;return 1;}
API int api_student_count(void){Student s;int n=0;FILE*f=fopen(STUDENT_FILE,"rb");if(!f)return 0;while(fread(&s,sizeof s,1,f)==1)n++;fclose(f);return n;}
API int api_get_student(int index,Student*out){Student s;int i=0;FILE*f;if(index<0||!out)return 0;f=fopen(STUDENT_FILE,"rb");if(!f)return 0;while(fread(&s,sizeof s,1,f)==1){if(i++==index){*out=s;fclose(f);return 1;}}fclose(f);return 0;}
API int api_get_student_by_id(int id,Student*out){Student s;FILE*f;if(!out)return 0;f=fopen(STUDENT_FILE,"rb");if(!f)return 0;while(fread(&s,sizeof s,1,f)==1)if(s.studentId==id){*out=s;fclose(f);return 1;}fclose(f);return 0;}
API int api_issue_book(int bookId,int studentId,long long*dueOut){Issue r;FILE*f;time_t now;struct tm due,*cur;if(!find_book(bookId,NULL))return 2;if(!student_exists(studentId))return 3;if(book_is_issued(bookId))return 4;now=time(NULL);cur=localtime(&now);if(!cur)return -1;due=*cur;due.tm_hour=23;due.tm_min=59;due.tm_sec=59;due.tm_mday+=LOAN_DAYS;due.tm_isdst=-1;r.bookId=bookId;r.studentId=studentId;r.issueDate=(long long)now;r.dueDate=(long long)mktime(&due);f=fopen(ISSUE_FILE,"ab");if(!f)return -1;if(fwrite(&r,sizeof r,1,f)!=1){fclose(f);return -1;}fclose(f);if(dueOut)*dueOut=r.dueDate;return 1;}
API int api_issue_count(void){Issue r;int n=0;FILE*f=fopen(ISSUE_FILE,"rb");if(!f)return 0;while(fread(&r,sizeof r,1,f)==1)n++;fclose(f);return n;}
API int api_get_issue(int index,Issue*out){Issue r;int i=0;FILE*f;if(index<0||!out)return 0;f=fopen(ISSUE_FILE,"rb");if(!f)return 0;while(fread(&r,sizeof r,1,f)==1){if(i++==index){*out=r;fclose(f);return 1;}}fclose(f);return 0;}
API int api_student_issue_count(int id){Issue r;int n=0;FILE*f=fopen(ISSUE_FILE,"rb");if(!f)return 0;while(fread(&r,sizeof r,1,f)==1)if(r.studentId==id)n++;if(f)fclose(f);return n;}
API int api_get_student_issue(int id,int index,Issue*out){Issue r;int i=0;FILE*f;if(index<0||!out)return 0;f=fopen(ISSUE_FILE,"rb");if(!f)return 0;while(fread(&r,sizeof r,1,f)==1)if(r.studentId==id){if(i++==index){*out=r;fclose(f);return 1;}}fclose(f);return 0;}
API int api_return_book(int bookId,int studentId,long long*daysOut,long long*fineOut){Issue r;int found=0;long long days=0,fine=0;FILE*f=fopen(ISSUE_FILE,"rb"),*t;if(!f)return 0;t=fopen(TEMP_FILE,"wb");if(!t){fclose(f);return -1;}while(fread(&r,sizeof r,1,f)==1){if(r.bookId==bookId&&r.studentId==studentId&&!found){found=1;days=late_days(r.dueDate,(long long)time(NULL));fine=days*FINE_PER_DAY;}else if(fwrite(&r,sizeof r,1,t)!=1){fclose(f);fclose(t);remove(TEMP_FILE);return -1;}}fclose(f);fclose(t);if(!found){remove(TEMP_FILE);return 0;}if(remove(ISSUE_FILE)!=0||rename(TEMP_FILE,ISSUE_FILE)!=0)return -1;if(daysOut)*daysOut=days;if(fineOut)*fineOut=fine;return 1;}
API long long api_current_fine(long long due){return late_days(due,(long long)time(NULL))*FINE_PER_DAY;}
API int api_loan_days(void){return LOAN_DAYS;}
API int api_fine_per_day(void){return (int)FINE_PER_DAY;}
