/**
 * @file rpmsgttf_client.c
 * @brief M55 字体适配。应用排版，OS 按 glyph ID 生成位图。
 */

#include "rpmsgttf_client.h"
#include "app_def.h"
#include "floatair_dbg.h"
#include "rpmsgttf.h"

#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <limits.h>
#include "floatair_fs.h"
#include "hb-ot.h"
#include <sys/queue.h>
#define STBTT_STATIC
#define STB_TRUETYPE_IMPLEMENTATION
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#include "lvgl/src/libs/tiny_ttf/stb_truetype_htcw.h"
#pragma GCC diagnostic pop

/* Include LVGL internals for draw_buf and cache types */
#include "lvgl/src/draw/lv_draw_buf.h"
#include "lvgl/src/core/lv_global.h"

/* Exported OS-side functions */
extern int  rpmsgttf_open_font(const char* path, int32_t font_size,
                               int32_t kerning, size_t cache_size,
                               int32_t* out_line_height, int32_t* out_base_line);
extern void rpmsgttf_close_font(int font_id);
extern int  rpmsgttf_get_glyph_dsc(int font_id, uint32_t unicode,
                                    uint32_t unicode_next,
                                    struct rpmsgttf_glyph_dsc_resp_s* out);
extern int  rpmsgttf_get_glyph_bmp(int font_id, uint32_t glyph_index,
                                    struct rpmsgttf_glyph_bmp_resp_s* out);
extern void rpmsgttf_release_glyph(int font_id, uint32_t pool_slot);

/* 同一路径的所有字体对象共享一份字库，首次需要复杂排版时才映射。 */
typedef struct shape_source {
    TAILQ_ENTRY(shape_source) link;
    size_t refs;
    hb_blob_t *blob;
    hb_face_t *face;
    stbtt_fontinfo info;
    char path[];
} shape_source_t;

static TAILQ_HEAD(shape_sources, shape_source) shape_sources = TAILQ_HEAD_INITIALIZER(shape_sources);

/* Font descriptor */
typedef struct {
    uint32_t magic;     ///< RPMSG TTF 私有描述符标识。
    int32_t font_id;
    int32_t font_size;
    int32_t kerning;
    int32_t line_height;
    int32_t base_line;
    /* Bitmap wrapper for LVGL — points to OS-side buffer */
    lv_draw_buf_t bitmap_wrapper;
    uint32_t      current_pool_slot;
    uint8_t       wrapper_in_use;
    shape_source_t *source;
    hb_font_t *shape_font;
    float shape_scale;
} rpmsgttf_font_desc_t;

#define RPMSGTTF_DESC_MAGIC 0x52545446u

static rpmsgttf_font_desc_t* rpmsgttf_get_desc(const lv_font_t* font)
{
    if (font == NULL || font->dsc == NULL) {
        return NULL;
    }

    rpmsgttf_font_desc_t* dsc = (rpmsgttf_font_desc_t*)font->dsc;
    if (dsc->magic != RPMSGTTF_DESC_MAGIC) {
        return NULL;
    }

    return dsc;
}

/* LVGL callbacks */
static bool rpmsgttf_get_glyph_dsc_cb(const lv_font_t* font,
                                       lv_font_glyph_dsc_t* dsc_out,
                                       uint32_t unicode_letter,
                                       uint32_t unicode_letter_next)
{
    rpmsgttf_font_desc_t* dsc = (rpmsgttf_font_desc_t*)font->dsc;

    if (unicode_letter < 0x20 ||
        unicode_letter == 0xf8ff ||
        unicode_letter == 0x200c) {
        dsc_out->box_w = 0;
        dsc_out->adv_w = 0;
        dsc_out->box_h = 0;
        dsc_out->ofs_x = 0;
        dsc_out->ofs_y = 0;
        dsc_out->format = LV_FONT_GLYPH_FORMAT_NONE;
        dsc_out->is_placeholder = false;
        dsc_out->entry = NULL;
        return true;
    }

    /* Ask OS layer (has its own metric cache) */
    struct rpmsgttf_glyph_dsc_resp_s resp;
    int ret = rpmsgttf_get_glyph_dsc(dsc->font_id, unicode_letter,
                                      unicode_letter_next, &resp);
    if (ret != 0) {
        floatair_err("[RTTF] glyph_dsc failed: font_id=%" PRId32 " U+%" PRIX32 " ret=%d",
                     dsc->font_id, unicode_letter, ret);
        return false;
    }

    /* Use kerned adv_w if available, otherwise base */
    if (font->kerning == LV_FONT_KERNING_NORMAL &&
        unicode_letter_next != 0 &&
        resp.adv_w_kerned != 0) {
        dsc_out->adv_w = resp.adv_w_kerned;
    } else {
        dsc_out->adv_w = resp.adv_w;
    }
    dsc_out->box_w = resp.box_w;
    dsc_out->box_h = resp.box_h;
    dsc_out->ofs_x = resp.ofs_x;
    dsc_out->ofs_y = resp.ofs_y;
    dsc_out->gid.index = resp.glyph_index;
    dsc_out->format = LV_FONT_GLYPH_FORMAT_A8;
    dsc_out->is_placeholder = false;
    dsc_out->entry = NULL;

    return true;
}

#define SHAPE_CACHE_BYTES (24u * 1024u)

struct shape_entry {
    TAILQ_ENTRY(shape_entry) link;
    const lv_font_t *font;
    lv_base_dir_t dir;
    uint32_t length;
    uint32_t count;
    int32_t width;
    lv_text_shape_glyph_t glyphs[]; /* 字形数组后紧接原始 UTF-8 字节。 */
};
TAILQ_HEAD(shape_entries, shape_entry);
static struct shape_entries shape_cache = TAILQ_HEAD_INITIALIZER(shape_cache);
static size_t shape_cache_bytes;
static unsigned shape_cache_users;

static size_t shape_entry_size(uint32_t count, uint32_t length)
{
    return sizeof(struct shape_entry) + count * sizeof(lv_text_shape_glyph_t) + length;
}

static void shape_cache_remove(struct shape_entry *entry)
{
    TAILQ_REMOVE(&shape_cache, entry, link);
    shape_cache_bytes -= shape_entry_size(entry->count, entry->length);
    lv_free(entry);
}

void rpmsgttf_shape_cache_clear(const lv_font_t *font)
{
    struct shape_entry *entry = TAILQ_FIRST(&shape_cache);
    while (entry) {
        struct shape_entry *next = TAILQ_NEXT(entry, link);
        if (!font || entry->font == font) shape_cache_remove(entry);
        entry = next;
    }
}

void rpmsgttf_shape_cache_enable(bool enable)
{
    if (enable) shape_cache_users++;
    else if (shape_cache_users && --shape_cache_users == 0) rpmsgttf_shape_cache_clear(NULL);
}

bool rpmsgttf_shape_cache_get(const lv_font_t *font, const char *text, uint32_t length,
                              lv_base_dir_t dir, lv_text_shape_run_t *out)
{
    struct shape_entry *entry;
    TAILQ_FOREACH(entry, &shape_cache, link) {
        if (entry->font != font || entry->dir != dir || entry->length != length ||
            memcmp(entry->glyphs + entry->count, text, length) != 0) continue;

        size_t bytes = entry->count * sizeof(*out->glyphs);
        out->glyphs = lv_malloc(bytes);
        if (!out->glyphs) return false;
        memcpy(out->glyphs, entry->glyphs, bytes);
        out->glyph_count = entry->count;
        out->width = entry->width;
        TAILQ_REMOVE(&shape_cache, entry, link);
        TAILQ_INSERT_HEAD(&shape_cache, entry, link);
        return true;
    }
    return false;
}

void rpmsgttf_shape_cache_put(const lv_font_t *font, const char *text, uint32_t length,
                              lv_base_dir_t dir, const lv_text_shape_run_t *run)
{
    if (!shape_cache_users || length > SHAPE_CACHE_BYTES - sizeof(struct shape_entry) ||
        run->glyph_count > (SHAPE_CACHE_BYTES - sizeof(struct shape_entry) - length) / sizeof(*run->glyphs))
        return;
    size_t bytes = shape_entry_size(run->glyph_count, length);
    while (shape_cache_bytes + bytes > SHAPE_CACHE_BYTES)
        shape_cache_remove(TAILQ_LAST(&shape_cache, shape_entries));

    struct shape_entry *entry = lv_malloc(bytes);
    if (!entry) return;
    entry->font = font;
    entry->dir = dir;
    entry->length = length;
    entry->width = run->width;
    entry->count = run->glyph_count;
    memcpy(entry->glyphs, run->glyphs, run->glyph_count * sizeof(*run->glyphs));
    memcpy(entry->glyphs + entry->count, text, length);
    TAILQ_INSERT_HEAD(&shape_cache, entry, link);
    shape_cache_bytes += bytes;
}

/* 由 M55 UI 线程管理。即使某个字号尚未排版，也计入字库引用。 */
static shape_source_t *retain_shape_source(const char *path)
{
    shape_source_t *source;
    TAILQ_FOREACH(source, &shape_sources, link) {
        if (strcmp(source->path, path) == 0) {
            source->refs++;
            return source;
        }
    }

    size_t length = strlen(path) + 1;
    if (length > SIZE_MAX - sizeof(*source)) return NULL;
    source = lv_malloc_zeroed(sizeof(*source) + length);
    if (!source) return NULL;
    memcpy(source->path, path, length);
    source->refs = 1;
    TAILQ_INSERT_HEAD(&shape_sources, source, link);
    return source;
}

static void release_shape_source(shape_source_t *source)
{
    if (--source->refs) return;
    TAILQ_REMOVE(&shape_sources, source, link);
    hb_face_destroy(source->face);
    hb_blob_destroy(source->blob);
    lv_free(source);
}

static void close_shape_file(void *file)
{
    floatair_fs_close(file);
}

static bool ensure_shape_face(shape_source_t *source)
{
    if (source->face) return true;

    void *file = floatair_fs_open(source->path, FLOATAIR_FS_MODE_RD);
    if (!file) return false;
    const void *data;
    uint32_t size;
    if (floatair_fs_map_readonly(file, &data, &size) != FLOATAIR_FS_OK || size < 12) {
        floatair_fs_close(file);
        return false;
    }

    /* blob 接管文件句柄，确保 HarfBuzz 和 stb 使用期间映射始终有效。 */
    hb_blob_t *blob = hb_blob_create_or_fail(data, size, HB_MEMORY_MODE_READONLY, file, close_shape_file);
    if (!blob) return false;
    hb_face_t *face = hb_face_create_or_fail(blob, 0);
    if (!face) {
        hb_blob_destroy(blob);
        return false;
    }
    int offset = stbtt_GetFontOffsetForIndex(data, 0);
    if (offset < 0 || !stbtt_InitFont(&source->info, data, offset) ||
        source->info.head < 0 || (uint32_t)source->info.head > size - 12) {
        hb_face_destroy(face);
        hb_blob_destroy(blob);
        return false;
    }
    source->blob = blob;
    source->face = face;
    return true;
}

static bool ensure_shape_font(rpmsgttf_font_desc_t *dsc)
{
    if (dsc->shape_font) return true;
    if (dsc->font_size > INT_MAX / 64 || !ensure_shape_face(dsc->source)) return false;

    /* face 与字号无关，缩放和 HarfBuzz font 按字号独立保存。 */
    hb_font_t *hb_font = hb_font_create(dsc->source->face);
    if (hb_font == hb_font_get_empty()) return false;
    hb_ot_font_set_funcs(hb_font);
    hb_font_set_scale(hb_font, dsc->font_size * 64, dsc->font_size * 64);
    dsc->shape_scale = stbtt_ScaleForMappingEmToPixels(&dsc->source->info, dsc->font_size);
    dsc->shape_font = hb_font;
    return true;
}

static hb_font_t *rpmsgttf_reference_hb_font(const lv_font_t *font)
{
    rpmsgttf_font_desc_t *dsc = rpmsgttf_get_desc(font);
    return dsc && ensure_shape_font(dsc) ? hb_font_reference(dsc->shape_font) : NULL;
}

static bool rpmsgttf_get_glyph_dsc_by_gid(const lv_font_t *font, lv_font_glyph_dsc_t *out,
                                           uint32_t glyph_id, int32_t advance_override)
{
    rpmsgttf_font_desc_t *dsc = rpmsgttf_get_desc(font);
    if (!dsc || !out || !glyph_id || !ensure_shape_font(dsc)) return false;
    const stbtt_fontinfo *info = &dsc->source->info;
    if (glyph_id >= (uint32_t)info->numGlyphs) return false;

    /* 与 OS 栅格器使用同一套 stb 像素取整，保证绘制缓冲与位图尺寸一致。 */
    int x1, y1, x2, y2, advance;
    stbtt_GetGlyphBitmapBox(info, glyph_id, dsc->shape_scale, dsc->shape_scale, &x1, &y1, &x2, &y2);
    stbtt_GetGlyphHMetrics(info, glyph_id, &advance, NULL);
    if (advance_override < 0) advance_override = (int32_t)(advance * dsc->shape_scale + 0.5f);
    *out = (lv_font_glyph_dsc_t){
        .adv_w = LV_MIN(advance_override, UINT16_MAX), .box_w = x2 - x1, .box_h = y2 - y1,
        .ofs_x = x1, .ofs_y = -y2, .gid.index = glyph_id, .resolved_font = font,
        .format = LV_FONT_GLYPH_FORMAT_A8,
    };
    return true;
}

static const void* rpmsgttf_get_glyph_bitmap_cb(lv_font_glyph_dsc_t* g_dsc,
                                                  lv_draw_buf_t* draw_buf)
{
    uint32_t glyph_index = g_dsc->gid.index;
    const lv_font_t* font = g_dsc->resolved_font;
    rpmsgttf_font_desc_t* dsc = (rpmsgttf_font_desc_t*)font->dsc;

    /* Provide draw_buf to rpmsgttf_get_glyph_bmp via resp fields:
     * m33_addr = buffer address, data_size = buffer capacity.
     * The function writes directly into this buffer. */
    struct rpmsgttf_glyph_bmp_resp_s resp;
    resp.m33_addr  = (uint32_t)(uintptr_t)draw_buf->data;
    resp.data_size = draw_buf->data_size;

    int ret = rpmsgttf_get_glyph_bmp(dsc->font_id, glyph_index, &resp);
    if (ret != 0) {
        floatair_err("[RTTF] glyph_bmp failed: font_id=%" PRId32 " gi=%" PRIu32 " ret=%d",
                     dsc->font_id, glyph_index, ret);
        return NULL;
    }

    /* Rasterization wrote directly into draw_buf->data — no memcpy needed */
    dsc->bitmap_wrapper.data = draw_buf->data;
    dsc->bitmap_wrapper.header = draw_buf->header;
    dsc->bitmap_wrapper.header.w = resp.w;
    dsc->bitmap_wrapper.header.h = resp.h;
    dsc->bitmap_wrapper.header.stride = resp.stride;
    dsc->bitmap_wrapper.header.cf = LV_COLOR_FORMAT_A8;
    dsc->bitmap_wrapper.data_size = resp.data_size;

    dsc->current_pool_slot = resp.pool_slot;
    dsc->wrapper_in_use = 1;

    g_dsc->entry = (lv_cache_entry_t*)&dsc->bitmap_wrapper;
    return &dsc->bitmap_wrapper;
}

static void rpmsgttf_release_glyph_cb(const lv_font_t* font,
                                       lv_font_glyph_dsc_t* g_dsc)
{
    rpmsgttf_font_desc_t* dsc = (rpmsgttf_font_desc_t*)font->dsc;

    if (dsc->wrapper_in_use) {
        rpmsgttf_release_glyph(dsc->font_id, dsc->current_pool_slot);
        dsc->wrapper_in_use = 0;
    }

    g_dsc->entry = NULL;
}

static const lv_font_shaping_t ttf_shaping = {
    .reference_font = rpmsgttf_reference_hb_font,
    .get_glyph_dsc = rpmsgttf_get_glyph_dsc_by_gid,
    .cache_get = rpmsgttf_shape_cache_get,
    .cache_put = rpmsgttf_shape_cache_put,
    .max_bytes = RPMSGTTF_SHAPE_MAX_BYTES,
    .max_glyphs = RPMSGTTF_SHAPE_MAX_GLYPHS,
};

/* Public API */
lv_font_t* rpmsgttf_create_font(const char* path, int32_t font_size,
                                 lv_font_kerning_t kerning, size_t cache_size)
{
    LV_UNUSED(cache_size);

    if (path == NULL || font_size <= 0) {
        floatair_err("[RTTF] create_font: invalid args");
        return NULL;
    }

    rpmsgttf_font_desc_t* dsc = lv_malloc_zeroed(sizeof(*dsc));
    if (dsc == NULL) {
        floatair_err("[RTTF] create_font: out of memory");
        return NULL;
    }

    int32_t line_height = 0;
    int32_t base_line = 0;

    int font_id = rpmsgttf_open_font(path, font_size,
                                      (int32_t)kerning, cache_size,
                                      &line_height, &base_line);
    if (font_id < 0) {
        floatair_err("[RTTF] create_font: open_font failed: %d", font_id);
        lv_free(dsc);
        return NULL;
    }

    dsc->font_id = font_id;
    dsc->font_size = font_size;
    dsc->kerning = (int32_t)kerning;
    dsc->line_height = line_height;
    dsc->base_line = base_line;
    dsc->magic = RPMSGTTF_DESC_MAGIC;

    /* Create LVGL font object */
    lv_font_t* out_font = lv_malloc_zeroed(sizeof(lv_font_t));
    if (out_font == NULL) {
        rpmsgttf_close_font(font_id);
        lv_free(dsc);
        floatair_err("[RTTF] create_font: out of memory for font obj");
        return NULL;
    }

    dsc->source = retain_shape_source(path);
    if (!dsc->source) {
        rpmsgttf_close_font(font_id);
        lv_free(dsc);
        lv_free(out_font);
        return NULL;
    }

    out_font->shaping = &ttf_shaping;
    out_font->get_glyph_dsc = rpmsgttf_get_glyph_dsc_cb;
    out_font->get_glyph_bitmap = rpmsgttf_get_glyph_bitmap_cb;
    out_font->release_glyph = rpmsgttf_release_glyph_cb;
    out_font->dsc = dsc;
    out_font->kerning = kerning;

    out_font->line_height = line_height;
    out_font->base_line = base_line;

    return out_font;
}

void rpmsgttf_destroy_font(lv_font_t* font)
{
    if (font == NULL) {
        return;
    }

    if (font->dsc != NULL) {
        rpmsgttf_font_desc_t* dsc = (rpmsgttf_font_desc_t*)font->dsc;
        if (dsc->wrapper_in_use) {
            rpmsgttf_release_glyph(dsc->font_id, dsc->current_pool_slot);
        }
        rpmsgttf_shape_cache_clear(font);
        hb_font_destroy(dsc->shape_font);
        release_shape_source(dsc->source);
        dsc->magic = 0;
        rpmsgttf_close_font(dsc->font_id);
        lv_free(dsc);
        font->dsc = NULL;
    }

    lv_free(font);
}
