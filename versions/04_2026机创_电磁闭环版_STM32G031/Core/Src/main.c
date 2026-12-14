/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2025 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
  
/**
************************************************************************************************
* @brief    独立驱动、姿态调节与参数控制
* @param    None
* @return   None
* @author   创源启明		2025.12.28
************************************************************************************************
**/
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "adc.h"
#include "dma.h"
#include "tim.h"
#include "usart.h"
#include "gpio.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include "elrs.h"
#include "AS5600_PWM.h"
#include <stdint.h>
#include <stdbool.h>
#include "motor.h"
#include "internal_flash.h"
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */
/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */

uint8_t M_pos[4]={NONE, NONE, NONE, NONE};
uint8_t E_pos[4]={NONE, NONE, NONE, NONE};

// 左右电机的基准点（中位角度//调小翅膀向上）
int16_t motor_L_midpoint   = 2000;
int16_t motor_R_midpoint   = 2000;

int motor_L_set;          //左电机目标角度
int motor_R_set;          //右电机目标角度


void motor_disable()//翅膀失能
{
	TIM2->CCR1=0;
	TIM2->CCR2=0;
	TIM2->CCR3=0;
	TIM2->CCR4=0;
	TIM3->CCR1=0;
	TIM3->CCR2=0;
	TIM3->CCR3=0;
	TIM3->CCR4=0;

}


// 分支消除的 int16 绝对值（两补码）
static inline uint16_t abs16_fast(int16_t x) {
    int16_t m = x >> 15;            // x<0 → -1；x>=0 → 0
    return (uint16_t)((x ^ m) - m); // 等价于 abs(x)
}
// ====== 定点余弦表（Q15），15 点：20°..160° ======
static const int16_t COS_Q15_15[9] = {
    30784, 25133,  16384,
    11207,     0, -11207,
   -16384,-25133,-30784
};
// 正式运行（Mode_L=2）扑翼幅值参数
#define FLAP_BASE_AMP 1500   // 增大基础摆幅
#define FLAP_YAW_GAIN 5      // 增大左右差动摆幅
#define FLAP_THR      6U     // 频率参数（越小越慢）
#define FLAP_KP       18     // Mode_L=2闭环力度，减小可让角度变化更柔和

// Q15 乘法： (a * b) >> 15
static inline int16_t q15_mul(int16_t a, int16_t b) {
    return (int16_t)(((int32_t)a * (int32_t)b) >> 15);
}

// ====== 非阻塞状态机的静态状态 ======
static uint8_t  sm_idx = 13;          // 0..14
static int8_t   sm_dir = 1;          // +1 正向 / -1 反向
static uint32_t sm_next_tick = 0;    // 下次步进的时刻（ms）
static uint8_t  thr = 0;
static inline uint8_t is_valid_ad_idx(uint8_t idx)
{
    return (idx < 4U);
}

static void Update_Debug_Watch_Vars(void)
{
	// 直接回显四路磁编码器原始ADC值（0~4095）
	elrs_data.angle_debug_m1 = AD_Value[0];
	elrs_data.angle_debug_m2 = AD_Value[1];
	elrs_data.angle_debug_m3 = AD_Value[2];
	elrs_data.angle_debug_m4 = AD_Value[3];
}
#ifndef MIN
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#endif
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */

/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
//int ii=0;
int16_t last_ad[4] = {0};
uint32_t a = 0;
uint32_t now;
static uint8_t ppm_prev_pin_level_b7 = 0;
/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */
  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_TIM2_Init();
  MX_TIM3_Init();
  MX_ADC1_Init();
  /* USER CODE BEGIN 2 */
	HAL_ADCEx_Calibration_Start(&hadc1);
	HAL_TIM_Base_Start(&htim2);
	HAL_TIM_PWM_Start(&htim2,TIM_CHANNEL_1);
	HAL_TIM_PWM_Start(&htim2,TIM_CHANNEL_2);
	HAL_TIM_PWM_Start(&htim2,TIM_CHANNEL_3);
	HAL_TIM_PWM_Start(&htim2,TIM_CHANNEL_4);
	HAL_TIM_Base_Start(&htim3);
	HAL_TIM_PWM_Start(&htim3,TIM_CHANNEL_1);
	HAL_TIM_PWM_Start(&htim3,TIM_CHANNEL_2);
	HAL_TIM_PWM_Start(&htim3,TIM_CHANNEL_3);
	HAL_TIM_PWM_Start(&htim3,TIM_CHANNEL_4);
	
	
	HAL_Delay(1000);		//等待上电完成
	Get_cali_data();			//从flash读取校准数据
	ELRS_Init();			//接收机初始化
	ppm_prev_pin_level_b7 = (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_7) == GPIO_PIN_SET) ? 1U : 0U;
	Chassis_PID_Init(); 	//电机PID初始化
	StarAndGetResult();
	last_ad[0] = AD_Value[0];
	last_ad[2] = AD_Value[2];
  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */

  while (1)
  {
	
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
	StarAndGetResult();
	Update_Debug_Watch_Vars();
	now = HAL_GetTick();
	a = now;
	{
		// PPM软采样兜底：在主循环检测PB7上升沿
		uint8_t pin_now_b7 = (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_7) == GPIO_PIN_SET) ? 1U : 0U;
		if ((ppm_prev_pin_level_b7 == 0U) && (pin_now_b7 == 1U))
		{
			ELRS_PPM_CaptureCallback((uint16_t)__HAL_TIM_GET_COUNTER(&htim2));
		}
		ppm_prev_pin_level_b7 = pin_now_b7;
	}
	 if(elrs_data.Switch_L == 0&&elrs_data.Switch_R == 0)//校准完成后两边开关关闭重启
     {
		if(state == Cali_ok)
			HAL_NVIC_SystemReset();
        motor_disable();
				sm_idx = 0;						// 0..14
				sm_dir = 1;          			// +1 正向 / -1 反向
				sm_next_tick = HAL_GetTick();	// 下次步进的时刻（ms）
	
	 }
    else if (elrs_data.Switch_L == 1&&elrs_data.Switch_R == 0)
    {

        if (elrs_data.Mode_L == 2)
        {
			motor_1_pid.Kp = FLAP_KP;
			motor_3_pid.Kp = FLAP_KP;
			const int16_t motor_L_ready		=	motor_L_midpoint	+	elrs_data.midpoint*2	+	elrs_data.midpoint_1*2;
			const int16_t motor_R_ready		=	motor_R_midpoint	+	elrs_data.midpoint*2	+	elrs_data.midpoint_1*2;

            // 幅值（保持与原设计一致：Pitch ± Yaw，整型）
            const int16_t ampR = (int16_t)(FLAP_BASE_AMP + elrs_data.Yaw*FLAP_YAW_GAIN);			
            const int16_t ampL = (int16_t)(FLAP_BASE_AMP - elrs_data.Yaw*FLAP_YAW_GAIN);
			thr = FLAP_THR;
			// 一个周期 30 步（15 去 + 15 回）
			// 频率 = thr/5  Hz；周期(ms) = 1000/f = 5000/thr
			// 每步时长 step_ms = 周期/30 = 5000 / (30*thr)
			const uint32_t STEPS = 30U;
			uint32_t step_ms = (5000U + (STEPS*thr/2U)) / (STEPS * thr);  // 四舍五入
			if (step_ms == 0) step_ms = 1;

			uint32_t tick = HAL_GetTick();
			
                if ((int32_t)(tick - sm_next_tick) >= 0)
                {
                    // 到时间：推进一步
                    int16_t c = COS_Q15_15[sm_idx];

                    // set = base - amp * cosQ15（定点）
                    Wings_Data.Wings_motor[0].Target_Angle	=	(int16_t)(motor_L_ready		-	q15_mul(ampL, c));
                    Wings_Data.Wings_motor[2].Target_Angle	=	(int16_t)(motor_R_ready		-	q15_mul(ampR, c));



                    // 安排下一次步进（按“绝对时标”推进，抖动小）
                    sm_next_tick += step_ms;

                    // 更新索引与方向（首尾“来回”扫）
                    if (sm_dir > 0) {
                        if (++sm_idx >= 8) { sm_idx = 8; sm_dir = -1; }
                    } else {
                        if (sm_idx-- == 0)   { sm_idx = 0;  sm_dir = +1; }
                    }
                }
//				Motor_PID_Control();
            
        }
        else if (elrs_data.Mode_L == 1)
		{
			motor_1_pid.Kp = 10;
			motor_3_pid.Kp = 10;
			// 基准角
			const int16_t ago_targetL		=	motor_L_midpoint	+	elrs_data.midpoint	+	elrs_data.midpoint_1	-	elrs_data.Yaw;
			const int16_t ago_targetR		=	motor_R_midpoint	+	elrs_data.midpoint	+	elrs_data.midpoint_1	+	elrs_data.Yaw;
			
			// 从当前值缓慢移动到目标值
			static uint32_t last_smooth_time = 0;
			const uint32_t SMOOTH_INTERVAL = 5; // 平滑间隔 5ms
			const int16_t MAX_STEP = 70;        // 最大步进值
			
			
			
			
			if ((int32_t)(now - last_smooth_time) >= SMOOTH_INTERVAL)
			{
				// 电机0（左前）平滑移动
				int16_t current0 = Wings_Data.Wings_motor[0].Corrective_Angle;
				if (current0 < ago_targetL) {
					current0 += MIN(MAX_STEP, ago_targetL - current0);
				} else if (current0 > ago_targetL) {
					current0 -= MIN(MAX_STEP, current0 - ago_targetL);
				}
				Wings_Data.Wings_motor[0].Target_Angle = current0;
				
				// 电机2（右前）平滑移动
				int16_t current2 = Wings_Data.Wings_motor[2].Corrective_Angle;
				if (current2 < ago_targetR) {
					current2 += MIN(MAX_STEP, ago_targetR - current2);
				} else if (current2 > ago_targetR) {
					current2 -= MIN(MAX_STEP, current2 - ago_targetR);
				}
				Wings_Data.Wings_motor[2].Target_Angle = current2;
				
				last_smooth_time = now;
			}
		
			
//			Motor_PID_Control();

			sm_idx = 0;						// 0..14
			sm_dir = 1;         			// +1 正向 / -1 反向
			sm_next_tick = HAL_GetTick();	// 下次步进的时刻（ms）
	
		}
        else if(elrs_data.Mode_L == 0)
		{
			motor_1_pid.Kp = 12;
			motor_3_pid.Kp = 12;
			// 目标角度
			const int16_t ago_targetL		=	1024;
			const int16_t ago_targetR		=	1024;

			
			// 从当前值缓慢移动到目标值
			static uint32_t last_smooth_time_mode0 = 0;
			const uint32_t SMOOTH_INTERVAL = 10; // 平滑间隔10ms
			const int16_t MAX_STEP = 70;         // 最大步进值
			
			if ((int32_t)(now - last_smooth_time_mode0) >= SMOOTH_INTERVAL)
			{
				// 电机0（左前）平滑移动
				int16_t current0 = Wings_Data.Wings_motor[0].Corrective_Angle;
				if (current0 < ago_targetL) {
					current0 += MIN(MAX_STEP, ago_targetL - current0);
				} else if (current0 > ago_targetL) {
					current0 -= MIN(MAX_STEP, current0 - ago_targetL);
				}
				Wings_Data.Wings_motor[0].Target_Angle = current0;

	
				// 电机2（右前）平滑移动
				int16_t current2 = Wings_Data.Wings_motor[2].Corrective_Angle;
				if (current2 < ago_targetR) {
					current2 += MIN(MAX_STEP, ago_targetR - current2);
				} else if (current2 > ago_targetR) {
					current2 -= MIN(MAX_STEP, current2 - ago_targetR);
				}
				Wings_Data.Wings_motor[2].Target_Angle = current2;

				
				last_smooth_time_mode0 = now;
			}
			if(abs16_fast(ago_targetL-Wings_Data.Wings_motor[0].Corrective_Angle)>200&abs16_fast(ago_targetL-Wings_Data.Wings_motor[0].Corrective_Angle)>200)
			{
			motor_1_pid.Kp=12*(float)abs16_fast(ago_targetL-Wings_Data.Wings_motor[0].Corrective_Angle)/(float)abs16_fast(ago_targetR-Wings_Data.Wings_motor[2].Corrective_Angle);
			motor_3_pid.Kp=12*(float)abs16_fast(ago_targetR-Wings_Data.Wings_motor[2].Corrective_Angle)/(float)abs16_fast(ago_targetL-Wings_Data.Wings_motor[0].Corrective_Angle);	
			}
//			Motor_PID_Control();

			sm_idx = 0;						// 0..14
			sm_dir = 1;          			// +1 正向 / -1 反向
			sm_next_tick = HAL_GetTick();	// 下次步进的时刻（ms）
	
		}

    }
	if(elrs_data.Switch_R == 1&&elrs_data.Switch_L == 0)//进入校准模式，需要把电机臂放平
	{
		if(state == Default)
		{
			for(uint8_t i = 0; i < 4; i++)
			{
				E_pos[i] = NONE;
				M_pos[i] = NONE;
				Wings_Data.Wings_motor[i].encoder_dir = 0;
				Wings_Data.Wings_motor[i].motor_dir = 0;
				Wings_Data.Wings_motor[i].MOTOR_MIDPOINT = 0;
			}
		}
		
		int16_t ad_diff[4];
		static int16_t Relative_Angle[6];
		ad_diff[0] = (int16_t)AD_Value[0] - last_ad[0];
		ad_diff[2] = (int16_t)AD_Value[2] - last_ad[2];
		Relative_Angle[0] += Encoder_unwrap(ad_diff[0]);
		Relative_Angle[2] += Encoder_unwrap(ad_diff[2]);
		
		if(elrs_data.Mode_R == 2)//编码器校准，先将左翅立起来，后将右翅立起来
		{
			state = Encoder_cali;
			motor_disable();
			if(!(Wings_Data.Wings_motor[0].encoder_dir && Wings_Data.Wings_motor[2].encoder_dir))
			{
				static uint8_t num = 0;
				switch(num)
				{
					case 0:
					{
						for(uint8_t i=0;i<4;i++)
						{
							if(abs16_fast(Relative_Angle[i])>=500U)
							{
								E_pos[0] = i;
								Wings_Data.Wings_motor[0].encoder_dir = Get_encoder_dir(Relative_Angle[i]);
								Relative_Angle[i] = 0;
								num++;
							}
						}
						break;
					}
					case 1:
					{
						for(uint8_t i=0;i<4;i++)
						{
							if(abs16_fast(Relative_Angle[i])>=500U)
							{
								E_pos[2] = i;
								Wings_Data.Wings_motor[2].encoder_dir = Get_encoder_dir(Relative_Angle[i]);
								Relative_Angle[i] = 0;
								num++;
							}
						}
						break;
					}
					default:
						break;	
				}
				
			}
			
			if (is_valid_ad_idx(E_pos[0]))
			{
				Relative_Angle[E_pos[0]] = 0;
			}
			if (is_valid_ad_idx(E_pos[2]))
			{
				Relative_Angle[E_pos[2]] = 0;
			}

		}
		else if(elrs_data.Mode_R == 1)//把两边翅膀打平
		{
			if(!(Wings_Data.Wings_motor[0].MOTOR_MIDPOINT&&Wings_Data.Wings_motor[2].MOTOR_MIDPOINT)
				&& is_valid_ad_idx(E_pos[0]) && is_valid_ad_idx(E_pos[2]))
			{
				Wings_Data.Wings_motor[0].MOTOR_MIDPOINT = Get_correct_ad(Wings_Data.Wings_motor[0].encoder_dir, AD_Value[E_pos[0]]);
				Wings_Data.Wings_motor[2].MOTOR_MIDPOINT = Get_correct_ad(Wings_Data.Wings_motor[2].encoder_dir, AD_Value[E_pos[2]]);
			}
			
			if(Wings_Data.Wings_motor[0].Corrective_Angle>=1500&&Wings_Data.Wings_motor[0].Corrective_Angle<=2500
				&&Wings_Data.Wings_motor[2].Corrective_Angle>=1500&&Wings_Data.Wings_motor[2].Corrective_Angle<=2500)
			{
				state = Motor_cali;
			}
		}
		else if(elrs_data.Mode_R == 0)//电机校准，两边电机停止运动后校准完成
		{
			if(state == Motor_cali)
			{
				static uint8_t num = 0;
				switch(num)
				{
					case 0:
					{
						TIM2->CCR1=0;TIM2->CCR2=500;
						for(uint8_t i=0;i<4;i++)
							if(Compare(Wings_Data.Wings_motor[i].Corrective_Angle, 2700, 1300))
							{
								M_pos[0] = i;
								Wings_Data.Wings_motor[i].motor_dir = Compare(Wings_Data.Wings_motor[i].Corrective_Angle, 2700, 1300);
								TIM2->CCR1=1000;TIM2->CCR2=1000;
								num++;
							}
						break;
					}
					case 1:
					{
						TIM3->CCR1=0;TIM3->CCR2=500;
						for(uint8_t i=0;i<4;i++)
						{
							if(i==M_pos[0])
								continue;
							if(Compare(Wings_Data.Wings_motor[i].Corrective_Angle, 2700, 1300))
							{
								M_pos[2] = i;
								Wings_Data.Wings_motor[i].motor_dir = Compare(Wings_Data.Wings_motor[i].Corrective_Angle, 2700, 1300);
								TIM3->CCR1=1000;TIM3->CCR2=1000;
								num++;
							}
						}
						break;
					}
					default:
						break;	
				}
				
				if(Wings_Data.Wings_motor[0].motor_dir && Wings_Data.Wings_motor[2].motor_dir)
					state = Flash_write;
			}

			if(state == Flash_write)//写入flash
			{
				Save_cali_data();
				state = Cali_ok;
			}
			
		}
			
	}
	
	if(elrs_data.Switch_L == 1)
		Motor_PID_Control();
	
	last_ad[0] = AD_Value[0];
	last_ad[2] = AD_Value[2];
}

  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Configure the main internal regulator output voltage
  */
  HAL_PWREx_ControlVoltageScaling(PWR_REGULATOR_VOLTAGE_SCALE1);

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.HSIDiv = RCC_HSI_DIV1;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSI;
  RCC_OscInitStruct.PLL.PLLM = RCC_PLLM_DIV1;
  RCC_OscInitStruct.PLL.PLLN = 8;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = RCC_PLLQ_DIV4;
  RCC_OscInitStruct.PLL.PLLR = RCC_PLLR_DIV2;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2) != HAL_OK)
  {
    Error_Handler();
  }
}

/* USER CODE BEGIN 4 */
/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}

#ifdef  USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
