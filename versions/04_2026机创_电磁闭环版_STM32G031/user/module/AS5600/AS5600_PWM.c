#include "AS5600_PWM.h"

/**
************************************************************************************************
* @brief    AS5600_PWM角度读取
* @param    None
* @return   None
* @author   创源启明		2025.12.28
************************************************************************************************
**/

void AS5600_PWM_Init(void)
{
	HAL_ADCEx_Calibration_Start(&hadc1);
}


uint16_t AD_Value[4];



HAL_StatusTypeDef hhStatue;

extern uint8_t E_pos[4];
extern bool ad_dir;
void StarAndGetResult(void){
    uint8_t front_idx, rear_idx;

	hhStatue=HAL_ADC_Start_DMA(&hadc1,(uint32_t*)AD_Value,4);
	if(hhStatue!=HAL_OK){
		AD_Value[0]=0;
		AD_Value[1]=0;
		AD_Value[2]=0;
		AD_Value[3]=0;
	}
	while (hdma_adc1.State!=HAL_DMA_STATE_READY);
	HAL_ADC_Stop_DMA(&hadc1);

    // 固定双编码器：前翅反馈用AD0，后翅反馈用AD2（U63）
    // 若E_pos无效(NONE=5)，自动回退到固定通道，保证开环/闭环都能持续读角度
    front_idx = (E_pos[0] < 4U) ? E_pos[0] : 0U;
    rear_idx  = (E_pos[2] < 4U) ? E_pos[2] : 2U;
    E_pos[0] = front_idx;
    E_pos[2] = rear_idx;

	Wings_Data.Wings_motor[0].Corrective_Angle = PROCESS_VALUE(Get_correct_ad(Wings_Data.Wings_motor[0].encoder_dir, AD_Value[front_idx]), Wings_Data.Wings_motor[0].MOTOR_MIDPOINT);
	Wings_Data.Wings_motor[2].Corrective_Angle = PROCESS_VALUE(Get_correct_ad(Wings_Data.Wings_motor[2].encoder_dir, AD_Value[rear_idx]), Wings_Data.Wings_motor[2].MOTOR_MIDPOINT);

}





