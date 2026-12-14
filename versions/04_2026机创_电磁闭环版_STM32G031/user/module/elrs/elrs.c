#include "elrs.h"
#include "usart.h"
#include "tim.h"
#include "string.h"

#define PPM_DEADZONE_US 5U
#define PPM_TIMER_PERIOD_US 20000U
/**
************************************************************************************************
* @brief    遥控器接收机通道函数
* @param    None
* @return   None
* @author   创源启明		2025.11.06
************************************************************************************************
**/
/**
 * 高速 int16_t 线性映射（带上下限钳位）
 */
static inline int16_t int16_Map(uint16_t x,
                                uint16_t in_min, uint16_t in_max,
                                int16_t out_min, int16_t out_max)
{
    if (in_max <= in_min) return out_min;  // 避免除零和参数错误

    // 钳位输入值
    if (x < in_min) x = in_min;
    else if (x > in_max) x = in_max;

    // 用 32 位防溢出
    int32_t num   = (int32_t)(x - in_min) * (out_max - out_min);
    int32_t denom = (int32_t)(in_max - in_min);

    return (int16_t)(out_min + num / denom);
}

/**
 * 带中位点的高速 int16_t 版本
 */
static inline int16_t int16_Map_with_median(uint16_t x,
                                            uint16_t in_min, uint16_t in_max, uint16_t median,
                                            int16_t out_min, int16_t out_max)
{
    if (in_max <= in_min || median <= in_min || median >= in_max)
        return out_min;

    int16_t out_mid = (int16_t)(((int32_t)out_min + out_max) / 2);

    if (x < median)
        return int16_Map(x, in_min, median, out_min, out_mid);
    else
        return int16_Map(x, median, in_max, out_mid, out_max);
}

// ----------------------------------------------------------

/**
 * 高速 int8_t 线性映射（带钳位）
 */
//static inline uint8_t int8_Map(uint16_t x,
//                              uint16_t in_min, uint16_t in_max,
//                              uint8_t out_min, uint8_t out_max)
//{
//    if (in_max <= in_min) return out_min;

//    if (x < in_min) x = in_min;
//    else if (x > in_max) x = in_max;

//    int16_t num   = (int16_t)(x - in_min) * (out_max - out_min);
//    int16_t denom = (int16_t)(in_max - in_min);

//    return (uint8_t)(out_min + num / denom);
//}

//static inline uint8_t int8_Map_with_median(uint16_t x,
//                                          uint16_t in_min, uint16_t in_max, uint16_t median,
//                                          uint8_t out_min, uint8_t out_max)
//{
//    if (in_max <= in_min || median <= in_min || median >= in_max)
//        return out_min;

//    uint8_t out_mid = (uint8_t)(((int16_t)out_min + out_max) / 2);

//    if (x < median)
//        return int8_Map(x, in_min, median, out_min, out_mid);
//    else
//        return int8_Map(x, median, in_max, out_mid, out_max);
//}
// 分支消除的 int16 绝对值（两补码）
static inline uint16_t abs16_fast(int16_t x) {
    int16_t m = x >> 15;            // x<0 → -1；x>=0 → 0
    return (uint16_t)((x ^ m) - m); // 等价于 abs(x)
}
static uint16_t ppm_values[PPM_CHANNEL_COUNT] = {1500, 1500, 1500, 1500, 1000, 1000, 1000, 1000};
static uint8_t ppm_channel_idx = 0;
static uint16_t ppm_last_capture = 0;

static void ELRS_Update_FromPPM(void)
{
    uint8_t i;
    for (i = 0; i < PPM_CHANNEL_COUNT; i++)
    {
        uint16_t v = ppm_values[i];
        if (v < 800) v = 800;
        if (v > 2200) v = 2200;
        if ((v > elrs_data.channels[i] + PPM_DEADZONE_US) || (v + PPM_DEADZONE_US < elrs_data.channels[i]))
        {
            elrs_data.channels[i] = v;
        }
    }

    elrs_data.Roll       = int16_Map_with_median(elrs_data.channels[3], 1000, 2000, 1500, -400, 400);
    elrs_data.Throttle   = int16_Map_with_median(elrs_data.channels[2], 1000, 2000, 1500, 5, 15);
    elrs_data.Yaw        = int16_Map_with_median(elrs_data.channels[0], 1000, 2000, 1500, -100, 100);
    elrs_data.midpoint_1 = int16_Map_with_median(abs16_fast(elrs_data.Yaw), 0, 100, 50, 0, 30);
    elrs_data.midpoint   = int16_Map_with_median(elrs_data.channels[1], 1000, 2000, 1500, -80, 80);
    if ((-5 < elrs_data.midpoint) && (elrs_data.midpoint < 5))
    {
        elrs_data.midpoint = 0;
    }

    elrs_data.Switch_L = (elrs_data.channels[4] < 1300U) ? 0U : 1U;
    // CH7 三挡负责主运行模式（Mode_L）
    elrs_data.Mode_L   = (elrs_data.channels[6] > 1700U) ? 2U : ((elrs_data.channels[6] > 1300U) ? 1U : 0U);
    elrs_data.Switch_R = (elrs_data.channels[7] < 1300U) ? 0U : 1U;
    // CH6 三挡负责校准流程选择（与参考代码一致）
    elrs_data.Mode_R   = (elrs_data.channels[5] > 1700U) ? 2U : ((elrs_data.channels[5] > 1300U) ? 1U : 0U);
}

void ELRS_Init(void)
{
    uint8_t i;
    ppm_channel_idx = 0;
    ppm_last_capture = __HAL_TIM_GET_COUNTER(&htim2);
    elrs_data.ppm_debug_edge_count = 0;
    elrs_data.ppm_debug_frame_count = 0;
    elrs_data.ppm_debug_last_diff_us = 0;
    elrs_data.ppm_debug_last_channel_idx = 0;
    elrs_data.angle_debug_m1 = 0;
    elrs_data.angle_debug_m2 = 0;
    elrs_data.angle_debug_m3 = 0;
    elrs_data.angle_debug_m4 = 0;
    for (i = 0; i < 16; i++)
    {
        elrs_data.channels[i] = 1500;
    }
    for (i = PPM_CHANNEL_COUNT; i < 16; i++)
    {
        elrs_data.channels[i] = 1000;
    }
    ELRS_Update_FromPPM();
}

ELRS_Data elrs_data;
void ELRS_UARTE_RxCallback(uint16_t Size)
{
    (void)Size;
}

void ELRS_PPM_CaptureCallback(uint16_t current_capture)
{
    uint16_t diff = (current_capture >= ppm_last_capture) ?
                    (current_capture - ppm_last_capture) :
                    ((uint16_t)(PPM_TIMER_PERIOD_US - ppm_last_capture + current_capture));
    ppm_last_capture = current_capture;
    elrs_data.ppm_debug_edge_count++;
    elrs_data.ppm_debug_last_diff_us = diff;
    elrs_data.ppm_debug_last_channel_idx = ppm_channel_idx;

    if (diff > 3000U)
    {
        if (ppm_channel_idx >= PPM_CHANNEL_COUNT)
        {
            elrs_data.ppm_debug_frame_count++;
            ELRS_Update_FromPPM();
        }
        ppm_channel_idx = 0U;
        return;
    }

    if (ppm_channel_idx < PPM_CHANNEL_COUNT)
    {
        ppm_values[ppm_channel_idx++] = diff;
    }
}

