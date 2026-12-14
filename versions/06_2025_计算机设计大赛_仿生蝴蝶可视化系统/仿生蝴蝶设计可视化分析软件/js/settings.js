// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    addMessageStyles();
    initializeSettings();
});

// 初始化设置页面
function initializeSettings() {
    // 初始化消息提示系统
    initializeMessage();
    
    // 初始化侧边栏分类切换
    initializeCategorySwitch();
    
    // 初始化参数联动
    initializeParamLinkage();

    // 初始化按钮事件
    initializeButtons();
    
    // 初始化搜索功能
    initializeSearch();
}

// 初始化侧边栏分类切换
function initializeCategorySwitch() {
    const categories = document.querySelectorAll('.category');
    categories.forEach(category => {
        category.addEventListener('click', () => {
            // 移除其他分类的active状态
            categories.forEach(c => c.classList.remove('active'));
            // 添加当前分类的active状态
            category.classList.add('active');
            
            // 更新主内容区域
            const categoryName = category.textContent.trim();
            updateMainContent(categoryName);
            
            // 显示切换提示
            showMessage(`已切换到${categoryName}设置`, 'info');
        });
    });
}

// 更新主内容区域
function updateMainContent(category) {
    const sectionHeader = document.querySelector('.section-header h2');
    sectionHeader.textContent = category;
    
    // 定义所有分类的参数组
    const paramGroups = {
        '机翼参数': [
            {
                title: '基础尺寸',
                params: [
                    {label: '翼展长度 (mm)', type: 'slider', min: 50, max: 200, value: 120},
                    {label: '翼弦长度 (mm)', type: 'slider', min: 20, max: 100, value: 60},
                    {label: '翼面积 (mm²)', type: 'slider', min: 1000, max: 10000, value: 4800}
                ]
            },
            {
                title: '角度设置',
                params: [
                    {label: '扭转角度 (°)', type: 'slider', min: 0, max: 45, value: 15},
                    {label: '展向角度 (°)', type: 'slider', min: 0, max: 90, value: 30},
                    {label: '迎角 (°)', type: 'slider', min: -10, max: 20, value: 5}
                ]
            },
            {
                title: '形状参数',
                params: [
                    {label: '前缘曲率', type: 'select', options: [
                        {value: 'low', label: '低曲率'},
                        {value: 'medium', label: '中等曲率', selected: true},
                        {value: 'high', label: '高曲率'}
                    ]},
                    {label: '翼型选择', type: 'select', options: [
                        {value: 'naca0012', label: 'NACA0012'},
                        {value: 'naca4412', label: 'NACA4412', selected: true},
                        {value: 'naca6412', label: 'NACA6412'}
                    ]},
                    {label: '翼尖形状', type: 'select', options: [
                        {value: 'elliptical', label: '椭圆形'},
                        {value: 'pointed', label: '尖锐型', selected: true},
                        {value: 'rectangular', label: '矩形'}
                    ]}
                ]
            }
        ],
        '飞行参数': [
            {
                title: '运动参数',
                params: [
                    {label: '飞行速度 (m/s)', type: 'slider', min: 0.1, max: 5, value: 2.5, step: 0.1},
                    {label: '扑动频率 (Hz)', type: 'slider', min: 1, max: 50, value: 25},
                    {label: '飞行高度 (m)', type: 'slider', min: 0, max: 10, value: 2, step: 0.1}
                ]
            },
            {
                title: '环境参数',
                params: [
                    {label: '空气密度 (kg/m³)', type: 'slider', min: 1.0, max: 1.4, value: 1.225, step: 0.001},
                    {label: '风速 (m/s)', type: 'slider', min: 0, max: 10, value: 2, step: 0.1},
                    {label: '温度 (°C)', type: 'slider', min: -10, max: 40, value: 20, step: 1}
                ]
            }
        ],
        '材料参数': [
            {
                title: '翼膜材料',
                params: [
                    {label: '弹性模量 (GPa)', type: 'slider', min: 1, max: 5, value: 2.5, step: 0.1},
                    {label: '泊松比', type: 'slider', min: 0.1, max: 0.5, value: 0.3, step: 0.01},
                    {label: '密度 (g/cm³)', type: 'slider', min: 0.8, max: 2.5, value: 1.2, step: 0.1},
                    {label: '材料类型', type: 'select', options: [
                        {value: 'nylon', label: '尼龙膜', selected: true},
                        {value: 'carbon_fiber', label: '碳纤维'},
                        {value: 'composite', label: '复合材料'}
                    ]}
                ]
            },
            {
                title: '骨架材料',
                params: [
                    {label: '弹性模量 (GPa)', type: 'slider', min: 50, max: 200, value: 120, step: 1},
                    {label: '抗弯强度 (MPa)', type: 'slider', min: 100, max: 500, value: 250, step: 10},
                    {label: '密度 (g/cm³)', type: 'slider', min: 1.5, max: 4.5, value: 2.8, step: 0.1},
                    {label: '材料类型', type: 'select', options: [
                        {value: 'carbon_rod', label: '碳纤维杆', selected: true},
                        {value: 'aluminum', label: '铝合金'},
                        {value: 'titanium', label: '钛合金'}
                    ]}
                ]
            },
            {
                title: '连接结构',
                params: [
                    {label: '接头类型', type: 'select', options: [
                        {value: 'flexible', label: '柔性接头', selected: true},
                        {value: 'rigid', label: '刚性接头'},
                        {value: 'hybrid', label: '混合接头'}
                    ]},
                    {label: '连接强度 (MPa)', type: 'slider', min: 50, max: 200, value: 100, step: 5}
                ]
            }
        ],
        '动力参数': [
            {
                title: '驱动系统',
                params: [
                    {label: '电机功率 (W)', type: 'slider', min: 1, max: 10, value: 5, step: 0.1},
                    {label: '电机转速 (rpm)', type: 'slider', min: 1000, max: 5000, value: 3000, step: 100},
                    {label: '驱动方式', type: 'select', options: [
                        {value: 'direct', label: '直接驱动', selected: true},
                        {value: 'gear', label: '齿轮传动'},
                        {value: 'linkage', label: '连杆机构'}
                    ]}
                ]
            },
            {
                title: '能源系统',
                params: [
                    {label: '电池容量 (mAh)', type: 'slider', min: 100, max: 1000, value: 500, step: 50},
                    {label: '工作电压 (V)', type: 'slider', min: 3, max: 12, value: 7.4, step: 0.1},
                    {label: '能量密度 (Wh/kg)', type: 'slider', min: 100, max: 300, value: 200, step: 10}
                ]
            },
            {
                title: '传动系统',
                params: [
                    {label: '传动比', type: 'slider', min: 1, max: 5, value: 2.5, step: 0.1},
                    {label: '机构效率 (%)', type: 'slider', min: 60, max: 95, value: 85, step: 1},
                    {label: '传动类型', type: 'select', options: [
                        {value: 'gear', label: '齿轮传动', selected: true},
                        {value: 'belt', label: '带传动'},
                        {value: 'chain', label: '链传动'}
                    ]}
                ]
            }
        ],
        '控制参数': [
            {
                title: '飞行控制',
                params: [
                    {label: '控制频率 (Hz)', type: 'slider', min: 10, max: 100, value: 50, step: 5},
                    {label: '响应时间 (ms)', type: 'slider', min: 10, max: 100, value: 30, step: 5},
                    {label: '控制模式', type: 'select', options: [
                        {value: 'auto', label: '自动控制', selected: true},
                        {value: 'semi', label: '半自动控制'},
                        {value: 'manual', label: '手动控制'}
                    ]}
                ]
            },
            {
                title: '姿态控制',
                params: [
                    {label: '俯仰增益', type: 'slider', min: 0.1, max: 2.0, value: 1.0, step: 0.1},
                    {label: '横滚增益', type: 'slider', min: 0.1, max: 2.0, value: 1.0, step: 0.1},
                    {label: '偏航增益', type: 'slider', min: 0.1, max: 2.0, value: 1.0, step: 0.1},
                    {label: '稳定模式', type: 'select', options: [
                        {value: 'gyro', label: '陀螺仪稳定', selected: true},
                        {value: 'acc', label: '加速度稳定'},
                        {value: 'fusion', label: '组合稳定'}
                    ]}
                ]
            },
            {
                title: '运动规划',
                params: [
                    {label: '路径类型', type: 'select', options: [
                        {value: 'linear', label: '线性路径', selected: true},
                        {value: 'curve', label: '曲线路径'},
                        {value: 'adaptive', label: '自适应路径'}
                    ]},
                    {label: '规划周期 (ms)', type: 'slider', min: 50, max: 500, value: 200, step: 50},
                    {label: '平滑系数', type: 'slider', min: 0.1, max: 1.0, value: 0.5, step: 0.1}
                ]
            }
        ]
    };
    
    // 清空并更新参数网格
    const mainContent = document.querySelector('.main-content');
    mainContent.innerHTML = `
        <div class="param-section">
            <div class="section-header">
                <h2>${category}</h2>
                <div class="tools">
                    <button class="tool-btn" title="重置为默认值">
                        <i class="mdi mdi-restore"></i>
                    </button>
                    <button class="tool-btn" title="批量编辑">
                        <i class="mdi mdi-pencil-box-multiple"></i>
                    </button>
                </div>
            </div>
            <div class="param-grid">
                ${(paramGroups[category] || []).map(group => `
                    <div class="param-group">
                        <h3>${group.title}</h3>
                        ${group.params.map(param => createParamItem(param)).join('')}
                    </div>
                `).join('')}
            </div>
        </div>
    `;

    // 重新初始化参数联动
    initializeParamLinkage();
}

// 创建参数项
function createParamItem(param) {
    if (param.type === 'slider') {
        return `
            <div class="param-item">
                <label>${param.label}</label>
                <div class="input-with-slider">
                    <input type="number" min="${param.min}" max="${param.max}" 
                           value="${param.value}" step="${param.step || 1}">
                    <input type="range" min="${param.min}" max="${param.max}" 
                           value="${param.value}" step="${param.step || 1}">
                </div>
            </div>
        `;
    } else if (param.type === 'select') {
        return `
            <div class="param-item">
                <label>${param.label}</label>
                <select class="styled-select">
                    ${param.options.map(option => `
                        <option value="${option.value}" ${option.selected ? 'selected' : ''}>
                            ${option.label}
                        </option>
                    `).join('')}
                </select>
            </div>
        `;
    }
    return '';
}

// 初始化参数联动
function initializeParamLinkage() {
    const sliderGroups = document.querySelectorAll('.input-with-slider');
    sliderGroups.forEach(group => {
        const numberInput = group.querySelector('input[type="number"]');
        const rangeInput = group.querySelector('input[type="range"]');
        
        // 数字输入框变化时更新滑动条
        numberInput.addEventListener('input', () => {
            rangeInput.value = numberInput.value;
        });
        
        // 滑动条变化时更新数字输入框
        rangeInput.addEventListener('input', () => {
            numberInput.value = rangeInput.value;
        });
    });
}

// 初始化搜索功能
function initializeSearch() {
    const searchInput = document.querySelector('.search-box input');
    searchInput.addEventListener('input', (e) => {
        const searchText = e.target.value.toLowerCase();
        const paramItems = document.querySelectorAll('.param-item');
        
        paramItems.forEach(item => {
            const label = item.querySelector('label').textContent.toLowerCase();
            if (label.includes(searchText)) {
                item.style.display = '';
            } else {
                item.style.display = 'none';
            }
        });
    });
}

// 初始化按钮事件
function initializeButtons() {
    // 导入配置
    document.querySelector('.import-btn').addEventListener('click', () => {
        // 实现导入功能
        showMessage('导入配置文件成功', 'success');
    });
    
    // 导出配置
    document.querySelector('.export-btn').addEventListener('click', () => {
        // 实现导出功能
        const config = collectCurrentConfig();
        downloadConfig(config);
    });
    
    // 重置按钮
    document.querySelector('.reset-btn').addEventListener('click', () => {
        if (confirm('确定要重置所有参数吗？')) {
            resetAllParams();
            showMessage('已重置所有参数到默认值', 'success');
        }
    });
    
    // 应用按钮
    document.querySelector('.apply-btn').addEventListener('click', () => {
        showApplyDialog();
    });
    
    // 取消按钮
    document.querySelector('.cancel-btn').addEventListener('click', () => {
        if (confirm('确定要取消更改吗？')) {
            window.location.href = 'home.html';
        }
    });

    // 初始化对话框按钮
    initializeDialogButtons();
}

// 初始化对话框按钮
function initializeDialogButtons() {
    const dialog = document.getElementById('applyDialog');
    
    // 关闭按钮
    dialog.querySelector('.close-btn').addEventListener('click', () => {
        hideApplyDialog();
    });
    
    // 取消按钮
    dialog.querySelector('.cancel-btn').addEventListener('click', () => {
        hideApplyDialog();
    });
    
    // 确认按钮
    dialog.querySelector('.confirm-btn').addEventListener('click', () => {
        applySettings();
        hideApplyDialog();
    });
}

// 显示应用设置对话框
function showApplyDialog() {
    const dialog = document.getElementById('applyDialog');
    updateSettingsSummary();
    dialog.classList.add('show');
}

// 隐藏应用设置对话框
function hideApplyDialog() {
    const dialog = document.getElementById('applyDialog');
    dialog.classList.remove('show');
}

// 更新设置摘要
function updateSettingsSummary() {
    const config = collectCurrentConfig();
    const summaryGroups = document.querySelectorAll('.summary-group');
    
    // 更新每个分组的值
    summaryGroups.forEach(group => {
        const groupName = group.querySelector('h4').textContent;
        const items = group.querySelectorAll('.summary-item');
        
        items.forEach(item => {
            const label = item.querySelector('.item-label').textContent.replace(':', '');
            const valueSpan = item.querySelector('.item-value');
            if (config[label]) {
                valueSpan.textContent = config[label];
            }
        });
    });
}

// 收集当前配置
function collectCurrentConfig() {
    const config = {};
    document.querySelectorAll('.param-item').forEach(item => {
        const label = item.querySelector('label').textContent;
        const value = item.querySelector('input[type="number"]')?.value || 
                     item.querySelector('select')?.value;
        config[label] = value;
    });
    return config;
}

// 下载配置文件
function downloadConfig(config) {
    const blob = new Blob([JSON.stringify(config, null, 2)], {type: 'application/json'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'butterfly_config.json';
    a.click();
    URL.revokeObjectURL(url);
}

// 重置所有参数
function resetAllParams() {
    document.querySelectorAll('.input-with-slider').forEach(group => {
        const numberInput = group.querySelector('input[type="number"]');
        const rangeInput = group.querySelector('input[type="range"]');
        const defaultValue = numberInput.getAttribute('value');
        numberInput.value = defaultValue;
        rangeInput.value = defaultValue;
    });
}

// 应用设置
function applySettings() {
    const config = collectCurrentConfig();
    // 这里可以添加应用设置的具体逻辑
    
    showMessage('参数设置已成功应用', 'success');
}

// 显示消息提示
function showMessage(text, type = 'success') {
    const messageBox = document.getElementById('messageBox');
    messageBox.innerHTML = `
        <div class="message ${type}">
            <i class="mdi mdi-${type === 'success' ? 'check-circle' : 'alert-circle'}"></i>
            <span>${text}</span>
        </div>
    `;
    
    // 3秒后自动隐藏
    setTimeout(() => {
        messageBox.innerHTML = '';
    }, 3000);
}

// 初始化消息提示系统
function initializeMessage() {
    // 创建消息容器（如果不存在）
    if (!document.getElementById('messageBox')) {
        const messageBox = document.createElement('div');
        messageBox.id = 'messageBox';
    messageBox.className = 'message-box';
        document.querySelector('.settings-footer').prepend(messageBox);
    }
}

// 添加一个新的消息类型样式
function addMessageStyles() {
    const style = document.createElement('style');
    style.textContent = `
        .message.info {
            background: #e6f7ff;
            color: #1890ff;
        }
    `;
    document.head.appendChild(style);
} 