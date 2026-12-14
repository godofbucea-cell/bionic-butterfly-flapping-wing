<div align="center">

# 🦋 仿生蝴蝶扑翼机
### Bionic Butterfly Flapping-Wing Aircraft · 从 Arduino 舵机扑翼到 STM32 电磁闭环飞控

![Arduino](https://img.shields.io/badge/2024-Arduino%20%2B%20ATmega328P-00979d)
![STM32](https://img.shields.io/badge/2026-STM32G031-03234b)
![Keil](https://img.shields.io/badge/IDE-Keil%20MDK--ARM-e4002b)
![CAD](https://img.shields.io/badge/CAD-SolidWorks%20%2F%20SketchUp-d62027)
![License](https://img.shields.io/badge/License-CC%20BY--NC--SA%203.0-lightgrey)

**一只会飞的机械蝴蝶：轻量化结构、扑翼传动、遥控飞控与闭环控制的持续迭代。**

</div>

---

## ✨ 项目简介

仿生蝴蝶扑翼机是一个跨越多个赛季持续迭代的仿生飞行机器人项目。项目从 **Arduino（ATmega328P）+ 双舵机** 驱动的扑翼方案起步，逐步演进到 **电机 + 齿轮减速 + 连杆传动** 的结构方案，并在 2026 年发展为基于 **STM32G031** 的 **电磁闭环** 飞控版本：通过 PPM 遥控输入、AS5600 磁编码器角度反馈与 PID 闭环控制驱动扑翼机构。

本仓库按时间与版本顺序整理了各阶段的控制代码、机械结构模型、PCB / 电路文件、工程图与演示视频，完整呈现这只机械蝴蝶的进化路径。

> **English:** A multi-season bionic butterfly flapping-wing aircraft project. It started with an Arduino (ATmega328P) dual-servo flapping design, evolved through motor-driven gear-reduction and linkage transmissions, and reached a 2026 STM32G031 electromagnetic closed-loop flight controller using PPM receiver input, AS5600 magnetic encoder feedback and PID control. This repository organizes each version's code, CAD models, PCB files, drawings and demo videos in chronological order. The 2026 firmware is derived from the open-source 创源启明 butterfly controller firmware and is licensed under CC BY-NC-SA 3.0.

![飞行演示](media/demo_flight.jpg)

## 🧭 版本演进

| 版本目录 | 时期 | 主要内容 |
|---|---|---|
| [versions/01_2023_FS1906原始Arduino代码](versions/01_2023_FS1906原始Arduino代码) | 2023 | FS1906 原始 Arduino 舵机控制代码 |
| [versions/02_2024机创_Arduino舵机版](versions/02_2024机创_Arduino舵机版) | 2023–2025 | 2024 机创赛 Arduino 舵机版：修改后的控制代码、控制板 Gerber、结构模型、打印件、工程图 |
| [versions/03_2024-2026_电机减速传动结构](versions/03_2024-2026_电机减速传动结构) | 2022–2025（文件日期） | 电机驱动的齿轮减速组、连杆 / 摆臂机构、三维模型、电驱板工程 |
| [versions/04_2026机创_电磁闭环版_STM32G031](versions/04_2026机创_电磁闭环版_STM32G031) | 2026 | STM32G031 电磁闭环飞控固件（Keil 工程） |
| [versions/05_2025_专利_Bionic_butterfly](versions/05_2025_专利_Bionic_butterfly) | 2025 | 专利交底书与对应的英文命名装配模型 |
| [versions/06_2025_计算机设计大赛_仿生蝴蝶可视化系统](versions/06_2025_计算机设计大赛_仿生蝴蝶可视化系统) | 2025 | 仿生蝴蝶设计可视化分析软件（前端页面与部分后端服务代码） |
| [media/luban_cup](media/luban_cup) | 2025 | 鲁班杯演示视频 |

### 01 · 2023 FS1906 原始 Arduino 代码
`butterfly_FS1906.ino`：基于 `Servo.h` 的双舵机扑翼控制程序，通过 PPM 接收机信号读取遥控器通道。它是后续 Arduino 版本的起点。

### 02 · 2024 机创赛 Arduino 舵机版
- **控制代码**：`蝴蝶代码/` 下保存了两版修改后的 `butterfly_FS1906_changed` 程序（早期修改版与当前版本），在原始代码基础上调整了扑翼幅度等参数。
- **控制板**：ATmega328P 控制板的 Gerber 生产文件、BOM 与坐标文件、材料清单。
- **机械结构**：SketchUp 源文件（70 翼展大蝴蝶组件 1906）、多轮 SolidWorks 结构迭代（舵机臂 2.0 / 3.0 / 3.25、齿轮方案、总装配）、翅膀图纸，以及 2025.4.13 新蝴蝶三维模型。
- **制造文件**：STL / 3MF 打印件、总装配工程图 PDF。

### 03 · 电机减速传动结构
- 齿轮减速组装配体及装配动画（`减速组/*.mp4`）
- 空心杯减速电机、摆臂、摇臂、离心盘等机构建模（SLDPRT / STEP / STL）
- 整机三维模型、一体化翅膀、蝴蝶测试器
- 电驱板嘉立创 EDA 工程 `ProPrj_仿生蝴蝶-电驱板_2025-12-02.epro`

### 04 · 2026 机创赛 电磁闭环版（STM32G031）
- 主控：STM32G031，STM32 HAL 库，Keil MDK-ARM 工程（`MDK-ARM/fly.uvprojx`）
- 遥控输入：PPM 信号（PB7）
- 闭环控制：AS5600 磁编码器获取翅轴角度反馈，PID 控制，电机 PWM 驱动
- 参数保存：标定参数写入片内 Flash

### 05 · 2025 专利资料
专利交底书《基于Arduino的仿生蝴蝶扑翼机》，以及英文命名的零件与装配体模型（与 2025.4.13 新蝴蝶模型中相同的零件未重复收录）。

### 06 · 2025 计算机设计大赛：仿生蝴蝶设计可视化分析软件
包含登录、首页、设计、可视化、设置等前端页面（HTML / CSS / JavaScript）和部分 Python 服务代码（设计、可视化、首页、设置），以及使用说明书。**注意：仓库中的后端代码是提交材料中的部分服务模块，引用了未包含在内的模块，不能直接运行。**

## 🎬 演示视频

- ▶️ [media/luban_cup/MyVideo_1.mp4](media/luban_cup/MyVideo_1.mp4)（1280×720，约 45 秒）
- ▶️ [media/luban_cup/MyVideo_2.mp4](media/luban_cup/MyVideo_2.mp4)（1280×720，约 5 秒）
- ▶️ [media/luban_cup/video_13408188923179607.mp4](media/luban_cup/video_13408188923179607.mp4)（竖屏 1080×1920，约 45 秒）
- 减速组装配动画：`versions/03_2024-2026_电机减速传动结构/减速组/`

## ⚡ 编译与使用

**2026 STM32 固件**
1. 使用 Keil MDK-ARM 打开 `versions/04_2026机创_电磁闭环版_STM32G031/MDK-ARM/fly.uvprojx`。
2. 选择 STM32G031 对应器件与下载器，编译并下载。

**Arduino 代码**
1. 使用 Arduino IDE 打开对应的 `.ino` 文件。
2. 选择 Arduino Uno / ATmega328P 开发板，编译并上传。

**机械与电路文件**：使用 SolidWorks、SketchUp、切片软件及嘉立创 EDA 打开对应格式的文件。

## 📜 来源与修改说明 / Attribution

2026 固件基于 **创源启明** 开源项目修改：

> 来源：创源启明蝴蝶四翼主控V1.0  
> 作者：淮南启悟创界科技有限公司 / 创源启明实验室  
> 协议：CC BY-NC-SA 3.0

将本仓库中的 2026 固件与随项目附带的原版参考代码（`参考代码` 目录，未收录进本仓库）逐文件比对（MD5），以下 13 个源文件 / 头文件存在差异，即在原开源代码基础上做过修改：

- `Core/Inc/main.h`
- `Core/Inc/stm32g0xx_it.h`
- `Core/Src/adc.c`
- `Core/Src/gpio.c`
- `Core/Src/main.c`
- `Core/Src/stm32g0xx_it.c`
- `Core/Src/tim.c`
- `Core/Src/usart.c`
- `user/module/AS5600/AS5600_PWM.c`
- `user/module/elrs/elrs.c`
- `user/module/elrs/elrs.h`
- `user/module/motor/motor.c`
- `user/module/motor/motor.h`

另外，Keil 工程文件 `MDK-ARM/fly.uvprojx` 和 `MDK-ARM/fly.uvoptx` 也与参考代码不同。其余源文件与参考代码一致。

## 📦 未收录内容

- 内容完全相同的重复文件（重复的打印件目录、重复的提交代码副本、`MyVideo_3.mp4` 等）
- 压缩包副本（`.zip` / `.rar`，其内容已解压收录或为重复）
- 第三方工具：USBASP / ProgISP 烧录工具、MXO-RC Tool
- 【CR-Lock电机】磁编双驱双翼2.3模型：第三方电机方案的参考模型
- Keil / Arduino 编译输出
- 含团队成员姓名、学号等信息的说明书、报告与论文，以及答辩 PPT

## 📄 许可证

本仓库采用 [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) 协议，全文见 [LICENSE](LICENSE)。要求署名原作者、不得用于商业用途、修改后以相同协议共享。

`Drivers/` 目录下的 STM32 HAL 与 CMSIS 文件由 STMicroelectronics 提供，适用其各自目录中的 LICENSE 文件。
