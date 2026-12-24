#include "floatair_dbg.h"
#include "app_lcd.h"
#include "elf_common.h"
#include "floatair_osal.h"
#include <nuttx/lcd/lcd_dev.h>
#include <lvgl.h>
#include "lvgl/src/core/lv_refr_private.h"
#include "common/message.h"
#include "system/system.h"
#include "system/system_runtime_ui.h"
#include "system/system_timer.h"

/* 由 OS 提供，清除字库度量、轮廓和位图缓存。 */
extern void rpmsgttf_cache_invalidate_all(void);

static lcd_state_t current_lcd_state = LCD_ON;
static uint8_t current_lcd_brightness = UINT8_MAX; ///< 最近一次设置到 LCD 硬件的亮度。
#define LCD_WAKE_RETRY_MS 50u

static bool s_wake_pending;
static uint32_t s_wake_last_attempt;

bool floatair_lcd_state_is_valid(lcd_state_t state)
{
    return state == LCD_OFF || state == LCD_ON;
}

const char* floatair_lcd_state_name(lcd_state_t state)
{
    if (state == LCD_OFF) {
        return "OFF";
    }
    if (state == LCD_ON) {
        return "ON";
    }
    return "INVALID";
}

/**
 * @brief 亮屏恢复后强制标记完整显示区域，确保双眼画面都重新刷新。
 * @return 无返回值。
 */
static void floatair_lcd_invalidate_full_display(void)
{
    lv_display_t *disp = lv_display_get_default();
    if (disp == NULL) {
        return;
    }

    int32_t hor_res = lv_display_get_horizontal_resolution(disp);
    int32_t ver_res = lv_display_get_vertical_resolution(disp);
    if (hor_res <= 0 || ver_res <= 0) {
        return;
    }

    lv_area_t area;
    lv_area_set(&area, 0, 0, hor_res - 1, ver_res - 1);
    lv_inv_area(disp, &area);
    floatair_info("lcd wake invalidate full display %ldx%ld", (long)hor_res, (long)ver_res);
}

lcd_state_t floatair_lcd_get_state(void)
{
    floatair_info("current lcd state: %u(%s)",
                  (unsigned)current_lcd_state,
                  floatair_lcd_state_name(current_lcd_state));
    return current_lcd_state;
}

/**
 * @brief 判断 LCD 是否处于灭屏状态。
 * @return true 表示 LCD 已灭屏，false 表示 LCD 处于亮屏状态。
 */
bool floatair_lcd_is_off(void)
{
    return current_lcd_state == LCD_OFF;
}

/**
 * @brief 唤醒重绘：清字体/图像缓存后全屏重绘并 flush 积压事件。
 * 须在 osal_ensure_active() 成功后调用：此时 flash 已就绪，先清缓存
 * 再重绘，避免唤醒窗口内读到的脏数据被缓存固化后继续复用。
 */
static void floatair_lcd_do_wake_repaint(void)
{
    rpmsgttf_cache_invalidate_all();
    lv_image_cache_drop(NULL);
    floatair_lcd_invalidate_full_display();
    system_runtime_state_flush_pending_after_screen_on();
    system_timer_flush_pending_after_screen_on();
    app_message_flush_pending_after_screen_on();
    system_ui_flush_pending_after_screen_on();
}

static void floatair_lcd_try_wake(void)
{
    s_wake_last_attempt = lv_tick_get();
    if (!osal_ensure_active()) {
        return;
    }

    s_wake_pending = false;
    current_lcd_state = LCD_ON;
    floatair_lcd_set_brightness(system_runtime_state_get_lcd_resume_brightness());
    system_update_time();
    floatair_lcd_do_wake_repaint();
    system_on_screen_wake_completed();
}

void floatair_lcd_poll_wake(void)
{
    if (s_wake_pending && lv_tick_elaps(s_wake_last_attempt) >= LCD_WAKE_RETRY_MS) {
        floatair_lcd_try_wake();
    }
}

void floatair_lcd_set_state(lcd_state_t state)
{
    if (!floatair_lcd_state_is_valid(state)) {
        floatair_err("reject invalid lcd state: %d, expected 0(OFF) or 1(ON)", (int)state);
        return;
    }
    floatair_info("lcd state: %u(%s) -> %u(%s)",
                  (unsigned)current_lcd_state,
                  floatair_lcd_state_name(current_lcd_state),
                  (unsigned)state,
                  floatair_lcd_state_name(state));
    if (state == LCD_ON) {
        if (current_lcd_state == LCD_OFF && !s_wake_pending) {
            system_timer_os_sleep_delay_cancel();
            s_wake_pending = true;
            floatair_lcd_try_wake();
        }
        return;
    }

    if (current_lcd_state == LCD_OFF && !s_wake_pending) {
        return;
    }
    s_wake_pending = false;
    if (current_lcd_state == LCD_ON) {
        system_ui_render_screen_off_frame();
        current_lcd_state = LCD_OFF;
        floatair_lcd_set_brightness(0);
    }
    if (!system_timer_os_sleep_delay_start()) {
        floatair_warn("start os sleep delay timer failed");
    }
}

void floatair_lcd_set_brightness(uint8_t brightness)
{
    int ret=0;
    floatair_info("set lcd brightness: %d", brightness);
    int fd = *(int *)lv_display_get_driver_data(lv_display_get_default());
    ret = ioctl(fd, LCDDEVIO_SETPOWER, (long)brightness);
    if (ret < 0)
    {
        floatair_err("Error: ioctl(LCDDEVIO_SETPOWER) failed");
        return;
    }
    current_lcd_brightness = brightness;
    return;
}

void floatair_lcd_commit_frame(lv_obj_t* target)
{
    if (floatair_lcd_is_off() || target == NULL || !lv_obj_is_valid(target)) {
        return;
    }

    lv_obj_invalidate(target);
    lv_refr_now(lv_obj_get_display(target));
}

uint16_t floatair_lcd_get_brightness(void)
{
    floatair_info("current_lcd_brightness: %u", (unsigned)current_lcd_brightness);
    return current_lcd_brightness;
}
