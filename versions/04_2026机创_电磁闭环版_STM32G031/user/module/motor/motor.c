#include "motor.h"
#include "elrs.h"
/**
************************************************************************************************
* @brief    电机控制任务，运动算法
* @param    None
* @return   None
* @author   创源启明		2025.12.28
************************************************************************************************
**/
// 外部变量声明
WINGS_DATA Wings_Data;
int16_t g_pitch_mix = 0;
int16_t g_tail_steer_mix = 0;

/************ 运动速度变量定义 *************/

int motor_1_set_pwm;
int motor_3_set_pwm;

int motor_pwm[4];

/************ PID结构体变量定义 *************/
pid_type_def motor_1_pid,motor_3_pid;
/************** 速度PID限幅设置 *************/
const float motore_max_out=12000,motor_max_iout=4095; //速度环总输出限幅 积分项限幅
/**电机PID初始化**/
void Chassis_PID_Init(void) 
{
	const float motor_1_speed_pid[3] = {MOTOR_1_SPEED_PID_KP, MOTOR_1_SPEED_PID_KI, MOTOR_1_SPEED_PID_KD};
	const float motor_3_speed_pid[3] = {MOTOR_3_SPEED_PID_KP, MOTOR_3_SPEED_PID_KI, MOTOR_3_SPEED_PID_KD};
	PID_init(&motor_1_pid, PID_POSITION, motor_1_speed_pid, motore_max_out, motor_max_iout);
	PID_init(&motor_3_pid, PID_POSITION, motor_3_speed_pid, motore_max_out, motor_max_iout);
}



uint8_t state = Default;


/*************** 电机PID计算 ****************/
void Motor_PID_Control(void)
{
	int8_t front_dir = Wings_Data.Wings_motor[0].motor_dir;
	int8_t rear_dir  = Wings_Data.Wings_motor[2].motor_dir;
	if (front_dir == 0) front_dir = 1;
	if (rear_dir == 0)  rear_dir = front_dir;

	Wings_Data.Wings_motor[0].Target_Speed = motor_pwm[0] =
		(int16_t)PID_calc(&motor_1_pid, Wings_Data.Wings_motor[0].Corrective_Angle , Wings_Data.Wings_motor[0].Target_Angle)
		* front_dir;
	Wings_Data.Wings_motor[2].Target_Speed = motor_pwm[2] =
		(int16_t)PID_calc(&motor_3_pid, Wings_Data.Wings_motor[2].Corrective_Angle , Wings_Data.Wings_motor[2].Target_Angle)
		* rear_dir;

	// 前翅与后翅保持同结构镜像输出（新增后翅电机）
	Set_Pwm(motor_pwm[0], motor_pwm[2], (int16_t)-motor_pwm[0], (int16_t)-motor_pwm[2]);
}

/**************************************************************************
Function: Assign a value to the PWM register to control wheel speed and direction
Input   : motor1_out - 电机1输出值, motor2_out - 电机2输出值
          motor3_out - 电机3输出值, motor4_out - 电机4输出值
Output  : none
函数功能：赋值给PWM寄存器，控制四个车轮转速与方向及舵机角度
入口参数：motor1_out - 电机1的输出值（来自Wings_Data或PID计算）
          motor2_out - 电机2的输出值
          motor3_out - 电机3的输出值  
          motor4_out - 电机4的输出值
返回  值：无
**************************************************************************/



// 分支消除的 int16 绝对值（两补码）
static inline uint16_t abs16_fast(int16_t x) {
    int16_t m = x >> 15;            // x<0 → -1；x>=0 → 0
    return (uint16_t)((x ^ m) - m); // 等价于 abs(x)
}

void Set_Pwm(int16_t m1, int16_t m2, int16_t m3, int16_t m4)
{
    // -------- Motor 1 --------
    uint16_t pwm1  = abs16_fast(m1);
    uint16_t mask1 = (uint16_t)-(m1 > 0);      // >0 → 0xFFFF；<=0 → 0x0000
    PWM_M1_2 = (uint16_t)(pwm1 & mask1);       // 正转：CH2=pwm
    PWM_M1_1 = (uint16_t)(pwm1 & ~mask1);      // 反/零：CH1=pwm

    // -------- Motor 2 --------
    uint16_t pwm2  = abs16_fast(m2);
    uint16_t mask2 = (uint16_t)-(m2 > 0);
    PWM_M2_2 = (uint16_t)(pwm2 & mask2);
    PWM_M2_1 = (uint16_t)(pwm2 & ~mask2);

    // -------- Motor 3 --------
    uint16_t pwm3  = abs16_fast(m3);
    uint16_t mask3 = (uint16_t)-(m3 > 0);
    PWM_M3_2 = (uint16_t)(pwm3 & mask3);
    PWM_M3_1 = (uint16_t)(pwm3 & ~mask3);

    // -------- Motor 4 --------
    uint16_t pwm4  = abs16_fast(m4);
    uint16_t mask4 = (uint16_t)-(m4 > 0);
    PWM_M4_2 = (uint16_t)(pwm4 & mask4);
    PWM_M4_1 = (uint16_t)(pwm4 & ~mask4);


}

int16_t Encoder_unwrap(int16_t value)
{
	if(value >= 3072)
		return value - 4095;
	else if(value <= -3072)
		return value + 4095;
	else if(abs(value)>100&&abs(value)<3072)
		return 0;
	else
		return value;
		
	
	
}

int8_t Get_encoder_dir(int16_t value)
{
	if(value < 0)
		return 1;
	else if(value > 0)
		return -1;
	
	return 0;	
}

uint16_t Get_correct_ad(int8_t encoder_dir, uint16_t ad_value)
{
	if(encoder_dir == 1)
		return ad_value;
	else if(encoder_dir == -1)
		return MAX_VALUE-ad_value;

	// 未校准方向时默认直通，避免角度被锁死在固定值
	return ad_value;
}

int8_t Compare(int16_t value, int16_t max, int16_t min)
{
	if(value != 0)
	{
		if(value > max)
			return 1;
		else if(value < min)
			return -1;
	}
	return 0;
	
}
