/**
 * @file rpmsgttf_client.h
 * @brief LVGL 本地字体服务与应用排版适配 API
 *
 * 应用从 ROMFS 只读映射取得排版数据，位图由字体服务生成。
 */
#pragma once

#include <lvgl/lvgl.h>
#include "lvgl/src/misc/lv_text_shape.h"
#include <stdint.h>
#include <stddef.h>

/**
 * @brief 创建一个使用 M55 本地字体服务的 TTF 字体对象。
 * @param[in] path TTF文件路径（只读 ROMFS 路径）。
 * @param[in] font_size 字号。
 * @param[in] kerning kerning模式。
 * @param[in] cache_size glyph缓存数量。
 * @return 成功时返回字体对象，失败时返回NULL。
 */
lv_font_t* rpmsgttf_create_font(const char* path, int32_t font_size,
                                 lv_font_kerning_t kerning, size_t cache_size);

/**
 * @brief 销毁一个使用 M55 本地字体服务的 TTF 字体对象。
 * @param[in] font 待销毁的字体对象。
 */
void rpmsgttf_destroy_font(lv_font_t* font);

/* 单个设备脚本分段允许使用的工作量上限。 */
#define RPMSGTTF_SHAPE_MAX_BYTES 4096u
#define RPMSGTTF_SHAPE_MAX_GLYPHS 2048u

/** 成对启用和释放缓存，最后一个使用者释放时清空缓存。 */
void rpmsgttf_shape_cache_enable(bool enable);
void rpmsgttf_shape_cache_clear(const lv_font_t *font);
/** 按字体、原文和方向查找排版结果。命中时调用方通过 lv_text_shape_run_destroy 释放结果。 */
bool rpmsgttf_shape_cache_get(const lv_font_t *font, const char *text, uint32_t length,
                              lv_base_dir_t dir, lv_text_shape_run_t *out);
void rpmsgttf_shape_cache_put(const lv_font_t *font, const char *text, uint32_t length,
                              lv_base_dir_t dir, const lv_text_shape_run_t *run);
