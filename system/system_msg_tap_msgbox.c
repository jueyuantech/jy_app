/**
 * @file system_msg_tap_msgbox.c
 * @brief TapMsgbox 手机协议处理实现。
 */
#include "message.h"

static bool system_tap_msgbox_unsupported(mpack_node_t node, msg_pack_t* msg) {
    (void)node;
    return msg != NULL && app_mpack_send_ack(msg, ErrNotReady);
}

app_cmd_func_t system_tap_msgbox_cmd_funcs[] = {
    {"showTapMsgbox", system_tap_msgbox_unsupported},
    {"showDownloadProgress", system_tap_msgbox_unsupported},
    {"closeTapMsgbox", system_tap_msgbox_unsupported},
    {"closeDownloadProgress", system_tap_msgbox_unsupported},
};
const size_t system_tap_msgbox_cmd_funcs_count =
    sizeof(system_tap_msgbox_cmd_funcs) / sizeof(system_tap_msgbox_cmd_funcs[0]);
