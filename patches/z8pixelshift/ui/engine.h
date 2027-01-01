/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Functions of the reviewed engine unit (resources/pixelshift.bin).  patcher.py checks every address by name. */
#ifndef PSU_ENGINE_H
#define PSU_ENGINE_H
#define ENGINE_MAGIC 0x42534d50u                  /* PSM_MAGIC in ../src/firmware.c */
#define ENGINE_spawn_worker 0x409917c8u
#define ENGINE_settle_unclaimed 0x40991ba8u
#define ENGINE_browser_save_text 0x40991c2cu
#define ENGINE_browser_release 0x40992184u
#define ENGINE_ps8_thumbnail_draw 0x40992498u
#define ENGINE_browser_reset_view 0x40994518u
#define ENGINE_browser_scan 0x40994ca0u
#define ENGINE_browser_status_release 0x4099526cu
#define ENGINE_browser_post 0x409a43c4u
#define ENGINE_psm_worker 0x409a4550u
#define ENGINE_psb_publish 0x409995e4u
#define ENGINE_psb_find_identity 0x40999908u
#define ENGINE_psb_toggle 0x40995828u
#define ENGINE_psb_select_unmerged 0x409956ecu
#define ENGINE_psb_confirm 0x40995660u
#define ENGINE_psb_back 0x4099561cu
#define ENGINE_psb_start 0x4099590cu
#define ENGINE_psm_group_mergeable 0x409996e4u
#define ENGINE_psm_frame_path 0x4099daacu
#define ENGINE_psm_probe_metadata 0x4099ae60u
#define E(name,type) ((type)(uintptr_t)ENGINE_##name)
#define e_spawn_worker E(spawn_worker,int (*)(void))
#define e_settle E(settle_unclaimed,int (*)(uint32_t))
#define e_save_text E(browser_save_text,void (*)(int))
#define e_release E(browser_release,void (*)(void))
#define e_reset_view E(browser_reset_view,void (*)(uint32_t))
#define e_scan E(browser_scan,void (*)(void))
#define e_status_release E(browser_status_release,void (*)(void))
#define e_post E(browser_post,int (*)(uint32_t))
#define e_publish E(psb_publish,int (*)(psb_browser *,uint32_t,const psm_scan *))
#define e_find E(psb_find_identity,int (*)(const psm_scan *,const psb_identity *,uint32_t *))
#define e_toggle E(psb_toggle,int (*)(psb_browser *,uint32_t))
#define e_select_unmerged E(psb_select_unmerged,int (*)(psb_browser *))
#define e_confirm E(psb_confirm,int (*)(psb_browser *))
#define e_back E(psb_back,int (*)(psb_browser *))
#define e_start E(psb_start,int (*)(psb_browser *,uint32_t))
#define e_mergeable E(psm_group_mergeable,int (*)(const psm_group *))
#define e_frame_path E(psm_frame_path,int (*)(const psm_scan *,const psm_group *,uint32_t,char *))
#define e_probe E(psm_probe_metadata,int (*)(const psm_platform *,int,uint32_t,psm_metadata *,void *))
#endif
