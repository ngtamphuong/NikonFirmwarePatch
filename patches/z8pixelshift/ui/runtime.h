/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Private state of the merge engine, copied unchanged from ../src/firmware.c (patcher.py compares the two). */
#ifndef PSU_RUNTIME_H
#define PSU_RUNTIME_H
#include "../src/job.h"
#include "../src/browser.h"
#include "../src/thumbnail.h"
#define FD_LIMIT 40u
typedef struct {
    int fd;
    uint32_t position;
} native_file;

typedef struct {
    native_file files[FD_LIMIT];
    uint32_t cancel_polls, rows, total;
    uint32_t phase, phase_first, phase_second; /* PS4: last step reported before the first row */
    uint32_t serial;                           /* PS5: the job this worker took */
    char drive;
    psm_list_fn listing;
    void *listing_context;
} native_context;
/* PS5: this page is zeroed by the cold-start ROM -> RAM copy only. An ordinary power OFF/ON is a warm start
   (stock loader 0x41184CF0 with W1 != 0 skips the copy): the page survives, while the OS and every task start
   again. PS4 kept "worker task created" here and, after a warm start, posted jobs to a task that no longer
   existed (body runs: "Starting" / "Stopping" for good). Nothing here is trusted across a power cycle now: each
   job gets a number (serial) that a live worker must take (claimed, compare-and-swap); the GUI creates a worker
   when the last one is not in the stock task registry, or when nobody takes the job within CLAIM_POLLS. */
typedef struct {
    uint32_t magic, state, cancel, status; /* state 0 idle, 1 job posted or running, 2 finished */
    uint32_t serial, claimed;              /* job number posted by the GUI / taken by a worker */
    uint32_t modal, menu_delay, timer_kind, wait_polls;
    void *page;
    void *worker;                          /* task block of the newest worker (heap, never freed or read) */
    uint32_t worker_id, workers, spawned, abandoned;
    native_context context;
    uint32_t gui_polls, timer_result;
    uintptr_t seen_container, seen_text, seen_bar;
    uint32_t exit_polls;
    /* PS7: the row that was confirmed (request) and the mode of the posted job; the worker's progress and result */
    uint32_t request, job_mode;
    uint32_t group_index, group_count, merged, targets, attempted, seconds;
    void *io_control;
    uint32_t io_worker_id,io_waits[2],io_timeout;
    psb_browser browser;
    void *scan_memory,*thumb_memory,*browser_page;
    psm_scan *scan;
    uint8_t *thumb_pixels;
    uint32_t browser_open,operation,return_to_list,thumb_requested,thumb_generation,merge_pending;
    uint32_t thumb_bank,thumb_readers[2],thumb_page[2],thumb_gen[2],thumb_valid[2],thumb_no_memory;
    uint32_t text_length[45],text_format[45];
    char saved_text[45][51];
    uint8_t saved_fonts[12][16];
    uint8_t saved_disabled[24];
    uint32_t native_phase,native_count,native_cursor,window_first;
    psb_identity focus;uint32_t focus_valid,restore_cursor;
    /* Original folder children are 0x118-byte embedded primitive nodes. Keep
       twenty additional leaves in private RAM; native list links and glyph
       caches retain their original ownership. Never allocate a fake pool node. */
    uint8_t status_nodes[20][0x118] __attribute__((aligned(8)));
    void *status_parent[20];
    /* PS11: the merge the progress page posted (modal_serial) and the result published for it. Only merge jobs
       publish here (serial last), so a browser scan or thumbnail job can never show as a finished merge. */
    uint32_t modal_serial;
    struct {uint32_t status,merged,targets,serial;} result;
    /* PS11: a merge that ended without its result on screen (the page was left while it ran, or the power went off):
       review_serial until the next OK on row 45 shows it once (review: this page instance only shows it). leaving:
       the page is left by its own OK/MENU. */
    uint32_t review_serial, review, leaving;
} psm_runtime;
#define R ((psm_runtime *)(uintptr_t)0xA0FFED000ull)
_Static_assert(sizeof(psm_runtime)==10496,"engine runtime layout");
#endif
