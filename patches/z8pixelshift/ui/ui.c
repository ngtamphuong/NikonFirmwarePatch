/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Screens of Pixel shift merge, v0.5.14: the list, the question, the progress and the result.
 *
 * The engine (../src, resources/pixelshift.bin) is unchanged: card scan, thumbnails, merge, its worker task and its
 * private state R.  This unit replaces its screens.  They follow stock screens of the camera:
 *   list      "Delete > Select date" (state 0x261): check boxes, right = select, zoom out = select all, OK = go on;
 *   question  "Copy image(s)" (0x28D), progress (0x288), complete (0x289) and failed (0x290), over the dimmed list.
 * pages.py makes the page records, layouts and texts; they come in one table, D.
 */
#include "runtime.h"
#include "engine.h"

#define FW(type,address) ((type)(uintptr_t)address)
#define fw_get FW(uint32_t (*)(uint32_t),0x403EC398)
#define fw_set FW(void (*)(uint32_t,uint32_t),0x403EC39C)
#define fw_hold_timer FW(void (*)(uint32_t),0x403884B8)
#define fw_hold_kind FW(uint32_t (*)(void),0x403884A0)
#define fw_hold_set FW(void (*)(uint32_t),0x40388300)
#define fw_timer FW(int (*)(uint32_t,uint32_t,void (*)(void)),0x403D7084)
#define fw_timer_cancel FW(void (*)(uint32_t),0x403D7144)
#define fw_sleep FW(void (*)(uint32_t),0x40D2D654)
#define fw_free FW(void (*)(void *),0x40D2C448)
#define fw_go FW(void (*)(uint32_t,uint32_t),0x403AD6A4)
#define fw_change FW(int (*)(uint32_t,uint32_t),0x403AD6D8)          /* change the page without a redraw */
#define fw_page FW(void *(*)(void),0x403DBDB4)
#define fw_container FW(void *(*)(uint32_t,void *),0x4039E810)
#define fw_node FW(void **(*)(void *,uint32_t),0x4032492C)
#define fw_child FW(void *(*)(void *,uint32_t,uint32_t),0x4050A6F0)
#define fw_attach FW(int (*)(void *,void *),0x403F19EC)
#define fw_visible FW(void (*)(void *,uint32_t),0x403F621C)
#define fw_content FW(void (*)(void *,uint32_t),0x403F645C)
#define fw_content_kind FW(int (*)(void *,uint32_t,uint32_t),0x40325D48)
#define fw_dirty FW(void (*)(void *,uint32_t),0x403F62B4)
#define fw_mark FW(void (*)(void *,uintptr_t),0x4039E848)
#define fw_redraw FW(void (*)(uintptr_t,uint32_t,uint32_t),0x403EFED8)
#define fw_bar FW(void (*)(void *,uint32_t),0x403F1AD8)
#define fw_rect FW(void (*)(void *,const int16_t *),0x4031E2A8)
#define fw_bind FW(int (*)(void *,uint32_t,uint32_t),0x4031E178)
#define fw_text_size FW(int (*)(void *,int16_t *),0x4031E430)
#define fw_wide FW(void (*)(const uint16_t *,uint32_t,uint32_t),0x403F2A58)
#define fw_language FW(uint32_t (*)(void),0x4032DB54)
#define fw_font FW(uint32_t (*)(uint32_t,uint32_t),0x4032E19C)
#define fw_menu_size FW(uint8_t (*)(uint32_t,uint32_t),0x4032E2A0)
#define fw_menu_scale FW(void (*)(uint32_t,uint32_t,uint8_t *,uint8_t *),0x4032E364)
#define fw_menu_tracking FW(uint8_t (*)(uint32_t,uint32_t),0x4032E554)
#define fw_orientation FW(uint32_t (*)(void),0x4038D658)
#define fw_list_layout FW(void (*)(void *),0x403AE874)
#define fw_view_layout FW(void (*)(void *),0x403AEB38)
#define fw_scrollbar FW(void (*)(void *),0x403AEC24)
#define fw_row_hide FW(void (*)(void *,uint32_t,uint32_t),0x403B1ED0)
#define fw_row_up FW(void (*)(void *,void *),0x403B1424)
#define fw_row_down FW(void (*)(void *,void *),0x403B1354)
#define fw_row_count FW(uint32_t (*)(void *),0x403AFED4)
#define fw_row_focus FW(void (*)(void *,uint32_t,uint32_t),0x403AFF78)
#define fw_view_id FW(uint32_t (*)(uint32_t),0x403F0DB8)
#define fw_view_rect FW(void (*)(uint32_t,void *),0x4039ED6C)
#define ROW_DRAW 0x4031F060u
#define REDRAW_PREDICATE 0x403EFE74u
#define RENDER_PREDICATE 0x403EFE48u
#define MENU_DELAY 0x0200171Eu
#define TASK_REGISTRY 0xA03203E08ull
#define TEXT_SLOTS 0xA032BD4A8ull
#define FONTS 0xA032BF0C8ull
#define MENU_LABEL 0x8AEu                  /* stock menu label whose size and spacing the texts take */

/* item numbers, nodes and borrowed text slots (the engine saves and restores slots FC..128h and these fonts) */
#define ROWS 20u
#define ROW_ITEM 0x4800u
#define SLOT 0xFCu
#define SLOT_MESSAGE 22u
#define SLOT_DIALOG 23u
#define SLOT_COUNTER 24u
#define SLOT_STATUS 25u
#define NAME_X 96
#define STATUS_X 274
#define NODE_COUNTER 0x1405u
#define NODE_MESSAGE 0x1406u
#define NODE_BAR 0x1334u
#define NODE_TEXT 0x133Fu
#define MENU_FONT 0x21Fu
#define CHILD_CHECK 0x4BA7u
#define CHILD_CARD 0x4BA8u
#define CHILD_THUMB 0x4BAAu
#define CHILD_STATUS 0x4BABu

#define STATE_HOST 0xBDu                   /* Pixel shift shooting */
#define STATE_LIST 0x1Du
#define STATE_PROGRESS 0xC5u
#define STATE_DIALOG 0x4E7u
#define STAY 0x68Cu
#define TIMER_LIST 0x1Au
#define TIMER_MERGE 0x1Bu
#define OPERATION_THUMBS 2u
#define OPERATION_MERGE 3u
#define STATUS_BUSY 17u

/* All stay until a key, as the stock messages.  D_FORMAT to D_CARD say why a group cannot be selected, D_MERGE_... why
   a merge failed. */
enum { D_QUESTION, D_COMPLETE, D_FORMAT, D_INCOMPLETE, D_CARD,
       D_MERGE_FORMAT, D_MERGE_INCOMPLETE, D_MERGE_CARD, D_MERGE_WRITE, D_MERGE_FAILED, D_COUNT };
enum { T_SCAN, T_NONE, T_SHOTS, T_DUPLICATE, T_MISSING, T_MERGED, T_NEW, T_COUNT };
typedef struct {
    uint64_t record[10];
} page_record;
typedef struct {
    uint64_t dialog_record;                /* the record of state 4E7h in RAM */
    page_record dialogs[D_COUNT];
    uint8_t row[40];                       /* menu language -> row of texts */
    const uint16_t *texts[][T_COUNT];
} ui_data;
#define D ((const ui_data *)(uintptr_t)UI_DATA)

typedef struct {
    uint32_t opening;                      /* 1 scanning before the page change, 2 changing the page */
    uint32_t inside;                       /* the next page is one of ours: keep the scan and the borrowed texts */
    uint32_t dialog, rescan, polls, ending;
    uint32_t ticked;                       /* the group under the cursor was selected by OK, not by the user */
} ui_state;
#define S ((ui_state *)(uintptr_t)(0xA0FFED000ull+0x2900u))

static uint32_t load32(const uint32_t *p){return __atomic_load_n(p,__ATOMIC_ACQUIRE);}
static void store32(uint32_t *p,uint32_t v){__atomic_store_n(p,v,__ATOMIC_RELEASE);}
void *memcpy(void *d,const void *s,size_t n){uint8_t *a=d;const uint8_t *b=s;while(n--)*a++=*b++;return d;}
void *memset(void *d,int v,size_t n){uint8_t *a=d;while(n--)*a++=(uint8_t)v;return d;}

/* ---- texts ---- */
static const uint16_t *label(uint32_t id){uint32_t n=fw_language();return D->texts[D->row[n<36?n:1]][id];}
typedef struct {uint16_t text[25];uint32_t n;} line;
static void put(line *l,uint16_t c){if(l->n<24)l->text[l->n++]=c;l->text[l->n]=0;}
static void add(line *l,const uint16_t *t){while(*t)put(l,*t++);}
static void number(line *l,uint32_t v){char b[10];unsigned n=0;do{b[n++]=(char)('0'+v%10);v/=10;}while(v);while(n)put(l,(uint16_t)b[--n]);}
/* File name of the first frame that is there, such as _DSC6918. */
static void group_name(line *l,const psm_group *g){
    char path[128];unsigned i=0;const char *p=path;
    while(i<g->count&&!(g->mask&(1u<<i)))++i;
    if(i==g->count||e_frame_path(R->scan,g,i,path))return;
    for(const char *q=path;*q;++q)if(*q=='\\')p=q+1;
    for(;*p&&*p!='.';++p)put(l,(uint16_t)*p);
}
/* Show l in a node, in the face, size and spacing of a stock menu label; smaller only if it is wider than width. */
static void show(void *node,uint32_t index,const line *l,int width,int force){
    static const uint16_t smaller[]={0x207,0x20a,0x20d,0x210,0x213};      /* stock presets: 28, 26, 24, 22, 20 px */
    uint32_t slot=SLOT+index,language=fw_language();
    /* The Chinese and Korean menu fonts have no underscore, with which file names begin in Adobe RGB. */
    if(language-8u<3u)for(unsigned i=0;i<l->n;++i)if(l->text[i]=='_')language=1;
    const uint8_t *entry=(const uint8_t *)(uintptr_t)(TEXT_SLOTS+24ull*slot);
    const uint16_t *old=*(const uint16_t *const *)(entry+8);
    if(!force&&*(const uint32_t *)entry==l->n){
        unsigned i=0;while(i<l->n&&old[i]==l->text[i])++i;
        if(i==l->n)return;
    }
    for(unsigned k=0;k<6;++k){
        uint32_t font=k?smaller[k-1]+(index>=SLOT_STATUS?1u:0u):MENU_FONT;
        uint8_t *style=(uint8_t *)(uintptr_t)(FONTS+16ull*font),vertical;int16_t size[2]={0,0};
        fw_wide(l->text,slot,font);
        style[0]=(uint8_t)fw_font(language,MENU_LABEL);
        fw_menu_scale(language,MENU_LABEL,&style[2],&vertical);
        style[3]=fw_menu_tracking(language,MENU_LABEL);
        if(!k)style[1]=fw_menu_size(language,MENU_LABEL);
        fw_bind(node,0,0);fw_bind(node,slot,4);
        if(!width||(fw_text_size(node,size)&&size[0]<=width))break;
    }
    fw_dirty(node,1);
}

/* ---- the worker, the scan and the end of a visit ---- */
static int worker_alive(void){
    uint32_t id=R->worker_id;
    if(!R->worker||id-1u>0x2FFu)return 0;
    const uint8_t *e=(const uint8_t *)(uintptr_t)(TASK_REGISTRY+16ull*id);
    return __atomic_load_n((const uint32_t *)e,__ATOMIC_ACQUIRE)==id&&
           __atomic_load_n((void *const *)(e+8),__ATOMIC_ACQUIRE)==R->worker&&
           *(uintptr_t *)((uint8_t *)R->worker+8)==ENGINE_psm_worker;
}
/* A posted job that no worker takes: another worker after 1 s, given up after 5 s (as the engine's own pages). */
static void watch_claim(void){
    if(load32(&R->state)!=1||load32(&R->claimed)==load32(&R->serial))return;
    if(++R->wait_polls==10&&R->spawned!=load32(&R->serial)){
        if(e_spawn_worker())R->spawned=load32(&R->serial);else e_settle(PSM_NO_MEMORY);
    }else if(R->wait_polls>=50)e_settle(STATUS_BUSY);
}
/* Ask the worker to stop and wait, at most 2 s as the stock retouch pages. */
static int stop_worker(void){
    if(load32(&R->state)==1){
        store32(&R->cancel,1);e_settle(PSM_CANCELLED);
        for(unsigned i=0;i<200&&load32(&R->state)==1;++i)fw_sleep(10);
    }
    return load32(&R->state)!=1;
}
/* The merge screens are left: give back memory, texts and the standby timer.  A worker that is still closing its
   files frees the scan itself once browser_open is 0. */
static void leave(void){
    if(!R->browser_open)return;
    store32(&R->browser_open,0);
    if(stop_worker()){e_release();store32(&R->state,0);}
    e_save_text(0);
    fw_set(MENU_DELAY,R->menu_delay);fw_hold_set(R->timer_kind);
}
static void go(uint32_t state){S->inside=1;fw_go(2,state);}
static void wait_scan(void){for(unsigned i=0;i<50&&load32(&R->state)==1;++i)fw_sleep(10);}
static void dialog(uint32_t kind){
    S->dialog=kind;memcpy((void *)(uintptr_t)D->dialog_record,&D->dialogs[kind],sizeof(page_record));go(STATE_DIALOG);
}

/* ---- the list ---- */
static void list_poll(void);
static int nothing(void *node,void *context){(void)node;(void)context;return 1;}
static const psm_group *group_at(uint32_t row){
    const psm_scan *s=R->browser.scan;row+=R->window_first;
    return R->browser.phase==PSB_LIST&&s&&row<s->ngroups?&s->groups[s->order[row]]:0;
}
static uint32_t visible(void){
    const psm_scan *s=R->browser.scan;
    if(R->browser.phase!=PSB_LIST||!s||s->ngroups<=R->window_first)return 0;
    uint32_t n=s->ngroups-R->window_first;return n<ROWS?n:ROWS;
}
static uint32_t cursor_of(void *page){return *(uint16_t *)((uint8_t *)page+0x58)+(uint32_t)*(uint16_t *)((uint8_t *)page+0x32);}
static void place(void *node,int x0,int y0,int x1,int y1){
    int16_t r[4]={(int16_t)x0,(int16_t)y0,(int16_t)x1,(int16_t)y1};fw_rect(node,r);memcpy((uint8_t *)node+0xc0,r,8);
}
/* The state of a group at the right of its row: shots and new, merged, ... or the reason why it cannot be merged. */
static void status_line(line *l,const psm_group *g){
    static const uint16_t he[]={'H','E',' ','R','A','W',0},dx[]={'D','X',0};
    unsigned found=0;for(unsigned i=0;i<g->count;++i)found+=g->mask>>i&1u;
    l->n=0;l->text[0]=0;
    if(g->status==PSM_UNSUPPORTED_NEF){add(l,he);return;}
    if(g->status==PSM_BAD_CROP){add(l,dx);return;}
    if(found!=g->count){number(l,found);put(l,'/');}
    number(l,g->count);
    if(found!=g->count)put(l,' ');else add(l,label(T_SHOTS));       /* short enough for the full text size */
    add(l,label(g->duplicate?T_DUPLICATE:g->status||found!=g->count?T_MISSING:g->merged?T_MERGED:T_NEW));
}
static void status_node(void *page,unsigned i,void *parent){
    if(R->status_parent[i]==parent)return;
    void *prototype=fw_child(page,ROW_ITEM+i,CHILD_CHECK);if(!prototype)return;
    uint8_t *node=R->status_nodes[i];
    memcpy(node,prototype,0x118);*(uint32_t *)node=CHILD_STATUS;
    fw_bind(node,0,0);fw_attach(parent,node);R->status_parent[i]=parent;
}
static void build_rows(void *page,uint32_t shown){
    uint32_t old=cursor_of(page);if(old<ROWS)fw_row_focus(page,old,0);
    for(unsigned i=0;i<ROWS;++i){
        void *n=fw_container(ROW_ITEM+i,(uint8_t *)page+0x18);if(!n)continue;
        const psm_group *g=group_at(i);int mergeable=g&&e_mergeable(g);
        status_node(page,i,n);
        /* Without groups one row stays, undrawn: the page gets its keys through the row under the cursor. */
        *(uintptr_t *)((uint8_t *)n+0x48)=g?ROW_DRAW:(uintptr_t)nothing;
        fw_row_hide(page,i,!g&&i);fw_dirty(n,g!=0);
        void *c=fw_child(page,ROW_ITEM+i,CHILD_THUMB);
        if(c){*(uint32_t *)((uint8_t *)c+8)=R->window_first+i;*(uintptr_t *)((uint8_t *)c+0x48)=ENGINE_ps8_thumbnail_draw;fw_visible(c,g!=0);}
        if((c=fw_child(page,ROW_ITEM+i,CHILD_CHECK))){fw_content_kind(c,1,0x126d);fw_visible(c,(uint32_t)mergeable);}
        if((c=fw_child(page,ROW_ITEM+i,CHILD_CARD))){fw_content_kind(c,1,!g?0u:g->card=='A'?0x15a0u:0x159fu);fw_visible(c,g!=0);}
        if((c=fw_child(page,ROW_ITEM+i,CHILD_STATUS)))fw_visible(c,g!=0);
    }
    *(uint16_t *)((uint8_t *)page+0x30)=(uint16_t)fw_row_count(page);
    *(uint16_t *)((uint8_t *)page+0x32)=0;*(uint16_t *)((uint8_t *)page+0x58)=0;
    fw_list_layout(page);
    uint32_t o=fw_orientation();if(o>1)o=0;
    const int16_t *view=(const int16_t *)(*(const uint8_t **)((uint8_t *)page+0x50)+0x22+o*8);int width=view[2]-view[0];
    for(unsigned i=0;i<ROWS;++i){
        void *n=fw_container(ROW_ITEM+i,(uint8_t *)page+0x18),*c;if(!n)continue;
        int16_t b[4];memcpy(b,(uint8_t *)n+0x10,8);b[2]=(int16_t)(b[0]+width);fw_rect(n,b);
        memcpy(b,(uint8_t *)n+0x10,8);int x=b[0],y=b[1],end=x+width;
        int16_t text[4]={(int16_t)(x+NAME_X),(int16_t)(y+8),(int16_t)(x+STATUS_X-8),(int16_t)(y+48)};memcpy((uint8_t *)n+0xc0,text,8);
        if((c=fw_child(page,ROW_ITEM+i,CHILD_CHECK)))place(c,x+8,y+10,x+44,y+46);
        if((c=fw_child(page,ROW_ITEM+i,CHILD_CARD)))place(c,x+50,y+10,x+90,y+46);
        if((c=fw_child(page,ROW_ITEM+i,CHILD_STATUS)))place(c,x+STATUS_X,y+8,end-84,y+48);
        if((c=fw_child(page,ROW_ITEM+i,CHILD_THUMB)))place(c,end-74,y+6,end-8,y+50);
    }
    fw_view_layout(page);fw_scrollbar(page);
    uint32_t cursor=R->restore_cursor&&R->browser.cursor>=R->window_first?R->browser.cursor-R->window_first:0;
    if(cursor>=shown)cursor=0;
    R->restore_cursor=0;*(uint16_t *)((uint8_t *)page+0x32)=(uint16_t)cursor;
    fw_row_focus(page,cursor,1);e_reset_view(cursor);fw_scrollbar(page);R->native_cursor=cursor;
}
int ui_list_refresh(void *page){
    if(!page||!R->browser_open||S->opening)return 0;
    psb_browser *b=&R->browser;uint32_t shown=visible();
    int rebuild=R->native_phase!=b->phase||R->native_count!=shown+1;
    if(rebuild){build_rows(page,shown);R->native_phase=b->phase;R->native_count=shown+1;}
    line l;
    for(unsigned i=0;i<shown;++i){
        const psm_group *g=group_at(i);uint32_t k=b->scan->order[R->window_first+i];
        void *n=fw_container(ROW_ITEM+i,(uint8_t *)page+0x18),*c=fw_child(page,ROW_ITEM+i,CHILD_CHECK);if(!n)continue;
        if(c)fw_content(c,b->selected[k/32]>>(k%32)&1u?0x126cu:0x126du);
        l.n=0;l.text[0]=0;group_name(&l,g);show(n,i,&l,STATUS_X-8-NAME_X,rebuild);fw_dirty(n,1);
        if((c=fw_child(page,ROW_ITEM+i,CHILD_STATUS))){
            /* The node centres its text, as the checkbox it was copied from: with the width of the text it starts at the
               left, in one column with the others. */
            int16_t r[4],row[4],size[2]={0,0};memcpy(r,(uint8_t *)c+0xc0,8);memcpy(row,(uint8_t *)n+0x10,8);
            int width=row[2]-84-r[0];
            status_line(&l,g);show(c,SLOT_STATUS+i,&l,width,rebuild);
            if(fw_text_size(c,size)&&size[0]>0&&size[0]<width)width=size[0];
            place(c,r[0],r[1],r[0]+width,r[3]);fw_dirty(c,1);
        }
    }
    void *n=fw_container(NODE_MESSAGE,(uint8_t *)page+0x18);
    if(n){
        int scanning=b->phase==PSB_SCANNING;l.n=0;l.text[0]=0;
        if(!scanning&&!shown)add(&l,label(T_NONE));
        else if(scanning&&S->polls>10)add(&l,label(T_SCAN));           /* only when the scan takes over a second */
        if(l.n)show(n,SLOT_MESSAGE,&l,0,rebuild);
        fw_visible(n,l.n!=0);fw_dirty(n,1);
    }
    if((n=fw_container(NODE_COUNTER,(uint8_t *)page+0x18))){
        uint32_t groups=shown?b->scan->ngroups:0;
        if(groups>ROWS){l.n=0;number(&l,R->window_first/ROWS+1);put(&l,'/');number(&l,(groups+ROWS-1)/ROWS);show(n,SLOT_COUNTER,&l,0,rebuild);}
        fw_visible(n,groups>ROWS);
    }
    fw_mark((uint8_t *)page+0x18,RENDER_PREDICATE);fw_redraw(REDRAW_PREDICATE,3,7);return 0;
}
static void list_poll(void){
    if(!R->browser_open||!R->browser_page)return;
    ++S->polls;watch_claim();
    if(load32(&R->state)==2){
        if(R->operation!=OPERATION_THUMBS&&R->browser.phase==PSB_SCANNING){
            if(R->status||e_publish(&R->browser,R->browser.generation,R->scan))R->browser.phase=PSB_EMPTY;
            else{
                uint32_t row=0;R->restore_cursor=R->focus_valid&&!e_find(R->scan,&R->focus,&row);
                R->browser.cursor=row;R->window_first=row/ROWS*ROWS;
            }
        }
        store32(&R->state,0);
    }
    if(R->browser.phase==PSB_LIST&&R->browser.scan->ngroups){
        int16_t view[4]={0};fw_view_rect(fw_view_id(2),view);                  /* rows are 56 pixels high, 2 apart */
        uint32_t first=R->window_first+(view[1]>0?(uint32_t)view[1]/58u:0u),bank=load32(&R->thumb_bank);
        store32(&R->thumb_requested,first);store32(&R->thumb_generation,R->browser.generation);
        if(load32(&R->state)!=1&&!R->thumb_no_memory&&R->thumb_pixels&&
           (bank>=2||R->thumb_page[bank]!=first||R->thumb_gen[bank]!=R->browser.generation))e_post(OPERATION_THUMBS);
    }
    ui_list_refresh(R->browser_page);fw_timer(TIMER_LIST,100,list_poll);
}
int ui_list_entry(void *page){
    int keep=S->opening==2||S->inside;S->inside=0;
    if(!worker_alive()){
        /* Warm start: the heap and every task of the last power-on are gone. */
        R->scan_memory=R->thumb_memory=0;R->scan=0;R->thumb_pixels=0;R->browser_open=0;R->browser.scan=0;keep=0;
        memset(R->status_parent,0,sizeof(R->status_parent));memset(R->status_nodes,0,sizeof(R->status_nodes));
        store32(&R->thumb_bank,UINT32_MAX);R->thumb_readers[0]=R->thumb_readers[1]=0;
    }
    if(!R->browser_open){
        e_save_text(1);R->window_first=0;R->focus_valid=R->restore_cursor=0;keep=0;S->rescan=0;
        R->menu_delay=fw_get(MENU_DELAY);R->timer_kind=fw_hold_kind();
        fw_hold_timer(UINT32_MAX);fw_set(MENU_DELAY,8);store32(&R->browser_open,1);
    }
    R->browser_page=page;R->native_phase=UINT32_MAX;R->native_count=0;R->return_to_list=R->merge_pending=0;
    if(!keep||S->rescan){
        S->rescan=S->polls=0;
        if(stop_worker()){store32(&R->state,0);e_scan();}
    }
    fw_timer_cancel(TIMER_LIST);return 0;           /* show_list draws, after the stock code has placed the rows */
}
int ui_list_exit(void *page){
    (void)page;R->browser_page=0;fw_timer_cancel(TIMER_LIST);e_status_release();
    if(!S->inside)leave();
    return 0;
}
/* The stock page change clears the screen, calls the page entry and only then places the rows.  So the page is changed
   without a redraw and the list drawn afterwards, once. */
static void show_list(void){
    S->opening=2;fw_change(2,STATE_LIST);S->opening=0;
    if(!R->browser_page){S->inside=0;leave();return;}
    fw_timer_cancel(TIMER_LIST);list_poll();
}
/* OK on the menu row.  The cards are scanned while the old page is still shown (at most half a second; a longer scan
   goes on behind the list). */
#define REQUEST_TARGET 0xCu
__attribute__((section(".text.entry"),used)) int ui_open(void *request){
    uint32_t *target=(uint32_t *)((uint8_t *)request+REQUEST_TARGET);
    if(R->magic!=ENGINE_MAGIC){memset(R,0,sizeof(*R));R->magic=ENGINE_MAGIC;}      /* first use after a cold start */
    memset(S,0,sizeof(*S));R->review_serial=R->review=R->modal=0;R->page=0;
    *target=STAY;S->opening=1;ui_list_entry(0);
    wait_scan();show_list();return 0;
}
static void turn_page(uint32_t first,uint32_t row){
    R->window_first=first;R->browser.cursor=first+row;R->restore_cursor=1;R->native_phase=UINT32_MAX;
    store32(&R->thumb_requested,UINT32_MAX);
}
/* Why the group cannot be merged, as a dialog. */
static uint32_t reason(const psm_group *g){
    return g->status==PSM_UNSUPPORTED_NEF||g->status==PSM_BAD_CROP?D_FORMAT:g->status==PSM_READ_ERROR?D_CARD:D_INCOMPLETE;
}
int ui_list_event(void *event,uint32_t code){
    psb_browser *b=&R->browser;void *page=R->browser_page;
    if(!page)return 0;
    if(code==0x27e||code==0x285||code==0x2a0||code==0x306){fw_go(2,STATE_HOST);return 0;}
    uint32_t shown=visible();
    if(!shown)return 0;
    uint32_t at=cursor_of(page),groups=b->scan->ngroups,last=(groups-1)/ROWS*ROWS;
    if(code==0x283||code==0x29d){
        if(!at&&last){uint32_t f=R->window_first?R->window_first-ROWS:last;turn_page(f,(groups-f<ROWS?groups-f:ROWS)-1);}
        else fw_row_up(page,event);
    }else if(code==0x284||code==0x29e){
        if(at+1>=shown&&last)turn_page(R->window_first<last?R->window_first+ROWS:0,0);
        else fw_row_down(page,event);
    }
    if(R->native_phase!=UINT32_MAX){at=cursor_of(page);if(at<shown){R->native_cursor=at;b->cursor=R->window_first+at;}}
    const psm_group *g=group_at(b->cursor-R->window_first);
    if(code==0x286||code==0x29f){
        if(g&&e_toggle(b,b->cursor)){dialog(reason(g));return 0;}
    }else if(code==0x2b0){
        uint32_t had=b->selected_count;e_select_unmerged(b);
        if(had==b->selected_count){b->selected_count=0;memset(b->selected,0,sizeof(b->selected));}     /* again: none */
    }else if(code==0x2ae||code==0x28b){
        /* Without a selection the group under the cursor is meant; the question names it. */
        S->ticked=!b->selected_count;
        if(S->ticked&&g&&e_toggle(b,b->cursor)){S->ticked=0;dialog(reason(g));return 0;}
        if(!e_confirm(b)){dialog(D_QUESTION);return 0;}
    }
    fw_timer_cancel(TIMER_LIST);list_poll();return 0;
}

/* ---- the dialogs ---- */
/* The first drawing of a dialog darkens the page behind it by the amount in byte CEh.  As in the stock copy progress the
   byte is cleared only to draw the open dialog again (update), or the page would be darkened twice. */
static void dialog_line(void *page,const line *l,int force,int update){
    void *c=fw_container(0x4bac,(uint8_t *)page+0x18);void **n=c?fw_node(c,NODE_TEXT):0;
    if(!n||!*n)return;
    if(l->n)show(*n,SLOT_DIALOG,l,0,force);
    fw_visible(*n,l->n!=0);
    if(!update)return;
    *((uint8_t *)c+0xce)=0;fw_dirty(c,1);fw_mark((uint8_t *)page+0x18,RENDER_PREDICATE);
}
static void dialog_text(void *page,int force){
    line l;l.n=0;l.text[0]=0;
    if(S->dialog==D_QUESTION){
        const psb_browser *b=&R->browser;
        if(b->target_count){group_name(&l,&R->scan->groups[b->targets[0]]);if(b->target_count>1){put(&l,' ');put(&l,'+');number(&l,b->target_count-1);}}
    }else if(S->rescan&&R->result.targets){number(&l,R->result.merged);put(&l,'/');number(&l,R->result.targets);}
    dialog_line(page,&l,force,0);
}
int ui_dialog_refresh(void *page){if(page)dialog_text(page,0);return 0;}
int ui_dialog_exit(void *page){(void)page;if(!S->inside)leave();return 0;}
/* Back to the list: as it was, or after a merge with the cards read again and the cursor on the same group. */
static void to_list(void){
    if(R->browser.phase==PSB_CONFIRM){e_back(&R->browser);if(S->ticked)e_toggle(&R->browser,R->browser.cursor);}
    S->ticked=0;
    if(S->rescan&&stop_worker()){S->rescan=0;S->polls=0;store32(&R->state,0);e_scan();wait_scan();}
    else R->restore_cursor=1;
    S->inside=1;show_list();
}
int ui_dialog_entry(void *page){
    S->inside=0;dialog_text(page,1);return 0;
}
/* Yes and No, or the key that closes a message; pages.py lets through the keys of the stock dialogs only. */
int ui_dialog_event(void *event,uint32_t code){
    void *page=fw_page();
    if(code==0x283||code==0x29d){fw_row_up(page,event);return 0;}
    if(code==0x284||code==0x29e){fw_row_down(page,event);return 0;}
    if(S->dialog==D_QUESTION&&(code==0x2ae||code==0x28b||code==0x286)&&!cursor_of(page)){
        if(stop_worker()&&!e_start(&R->browser,R->browser.generation)){go(STATE_PROGRESS);return 0;}
    }
    to_list();return 0;
}

/* ---- the merge ---- */
static void merge_text(void *page,int force,int update){
    uint32_t rows=load32(&R->context.rows),total=load32(&R->context.total),count=load32(&R->group_count),index=load32(&R->group_index);
    uint32_t part=total?(uint32_t)((uint64_t)rows*100u/total):0,all=count&&index?((index-1)*100u+part)/count:0;
    line l;l.n=0;l.text[0]=0;if(all>100)all=100;
    if(count>1&&index){number(&l,index);put(&l,'/');number(&l,count);put(&l,' ');put(&l,' ');}
    number(&l,all);put(&l,'%');
    void *c=fw_container(0x4bac,(uint8_t *)page+0x18);void **bar=c?fw_node(c,NODE_BAR):0;
    if(bar&&*bar)fw_bar(*bar,all);
    dialog_line(page,&l,force,update);
}
static void merge_result(void){
    uint32_t st=load32(&R->result.serial)==R->modal_serial?R->result.status:PSM_BAD_PLAN;
    if(!st&&(!R->result.targets||R->result.merged!=R->result.targets))st=PSM_BAD_PLAN;
    store32(&R->state,0);S->rescan=1;
    dialog(!st?D_COMPLETE:st==PSM_UNSUPPORTED_NEF||st==PSM_BAD_CROP?D_MERGE_FORMAT:
           st==PSM_BAD_GROUP?D_MERGE_INCOMPLETE:st==PSM_READ_ERROR||st==PSM_NO_CARD?D_MERGE_CARD:
           st==PSM_WRITE_ERROR?D_MERGE_WRITE:D_MERGE_FAILED);
}
static void merge_poll(void){
    void *page=R->page;
    if(!R->modal||!page)return;
    watch_claim();merge_text(page,0,1);fw_redraw(REDRAW_PREDICATE,3,7);
    if(load32(&R->state)!=1){if(!S->ending){S->ending=1;merge_result();}return;}
    fw_timer(TIMER_MERGE,100,merge_poll);
}
int ui_merge_entry(void *page){
    S->inside=S->ending=0;R->page=page;R->modal=1;R->job_mode=PSM_MODE_ALL;
    /* The worker is idle (ui_dialog_event); the thumbnails make room for the merge. */
    store32(&R->thumb_bank,UINT32_MAX);if(R->thumb_memory)fw_free(R->thumb_memory);
    R->thumb_memory=0;R->thumb_pixels=0;
    R->modal_serial=load32(&R->serial)+1;
    R->result.status=PSM_NO_MEMORY;R->result.merged=0;R->result.targets=R->browser.target_count;
    if(!e_post(OPERATION_MERGE))store32(&R->result.serial,R->modal_serial);   /* no worker could be started */
    merge_text(page,1,0);fw_timer_cancel(TIMER_MERGE);fw_timer(TIMER_MERGE,100,merge_poll);return 0;
}
int ui_merge_refresh(void *page){if(page&&R->modal)merge_text(page,0,0);return 0;}
/* The keys do nothing while a merge runs.  The shutter button leaves every menu page, outside the page's events: then
   the merge is cancelled and its partial file removed. */
int ui_merge_exit(void *page){
    (void)page;R->modal=0;R->page=0;fw_timer_cancel(TIMER_MERGE);
    if(!S->inside)leave();
    return 0;
}

/* ---- the card scan: which groups the engine can decode ---- */
/* The engine decodes lossless compression only.  Such a file has the curve 0096h in its maker note, starting 46 30;
   High efficiency files have no 0096h.  Without this test the group was offered and refused after the merge began. */
typedef struct {const psm_platform *p;int fd;uint32_t size,at,have;uint8_t *cache;} reader;
static const uint8_t *bytes_at(reader *r,uint32_t offset,uint32_t n){
    if(offset>r->size||n>r->size-offset)return 0;
    if(!r->have||offset<r->at||offset+n>r->at+r->have){
        r->at=offset&~63u;r->have=r->size-r->at;if(r->have>PSM_SCAN_CACHE)r->have=PSM_SCAN_CACHE;
        if(r->p->read_at(r->p->context,r->fd,r->at,r->cache,r->have)){r->have=0;return 0;}
    }
    return r->cache+(offset-r->at);
}
static uint32_t le(const uint8_t *b,unsigned n){uint32_t v=0;while(n--)v=v<<8|b[n];return v;}
/* value field of a tag: 1 found, 0 absent, -1 unreadable */
static int find_tag(reader *r,uint32_t ifd,uint32_t tag,uint32_t *value){
    const uint8_t *b=bytes_at(r,ifd,2);if(!b)return -1;
    uint32_t n=le(b,2);if(n>512)return -1;
    for(uint32_t i=0;i<n;++i){
        if(!(b=bytes_at(r,ifd+2+12*i,12)))return -1;
        if(le(b,2)==tag){*value=le(b+8,4);return 1;}
    }
    return 0;
}
int ui_probe(const psm_platform *p,int fd,uint32_t size,psm_metadata *m,void *cache){
    int st=e_probe(p,fd,size,m,cache);
    if(st||m->index!=1)return st;
    reader r={p,fd,size,0,0,cache};uint32_t exif,maker,at;const uint8_t *b=bytes_at(&r,4,4);
    if(!b||find_tag(&r,le(b,4),0x8769,&exif)!=1||find_tag(&r,exif,0x927c,&maker)!=1||!(b=bytes_at(&r,maker+14,4)))return 0;
    int found=find_tag(&r,maker+10+le(b,4),0x96,&at);
    if(found<0)return 0;                    /* unreadable: the merge itself reports it */
    if(found&&(b=bytes_at(&r,maker+10+at,2))&&b[0]==0x46&&b[1]==0x30)return 0;
    return found&&!b?0:PSM_UNSUPPORTED_NEF;
}
