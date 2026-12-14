// 全局变量
let charts = {};
let currentView = 'grid';
let autoUpdateInterval = null;

// 等待DOM加载完成
document.addEventListener('DOMContentLoaded', () => {
    initializeCharts();
    initializeEventListeners();
    initializeFilters();
    const optimizationCharts = initializeOptimizationCharts();
    
    // 监听参数变化并更新图表
    document.querySelectorAll('#paramOptimizeDialog input').forEach(input => {
        input.addEventListener('change', () => {
            updateCharts(optimizationCharts);
        });
    });

    const chart = initializeFlightPerformanceChart();
    
    // 监听环境参数和飞行参数的变化
    document.querySelectorAll('#flightAnalysisDialog input').forEach(input => {
        input.addEventListener('change', () => {
            const airDensity = parseFloat(document.getElementById('airDensity').value);
            const temperature = parseFloat(document.getElementById('temperature').value);
            const flightSpeed = parseFloat(document.getElementById('flightSpeed').value);
            const angleOfAttack = parseFloat(document.getElementById('angleOfAttack').value);
            
            // 计算新的性能数据
            const newData = calculatePerformance(airDensity, temperature, flightSpeed, angleOfAttack);
            
            // 更新图表和指标
            updateChart(chart, newData);
            updatePerformanceMetrics(newData);
        });
    });

    const stressAnalysis = initializeStressAnalysis();
    
    // 监听分析按钮点击事件
    document.querySelector('#strengthAnalysisDialog .analyze-btn').addEventListener('click', () => {
        // 获取参数值
        const elasticModulus = parseFloat(document.getElementById('elasticModulus').value);
        const poissonRatio = parseFloat(document.getElementById('poissonRatio').value);
        const aeroLoad = document.getElementById('aeroLoad').checked;
        const inertialLoad = document.getElementById('inertialLoad').checked;
        const gravityLoad = document.getElementById('gravityLoad').checked;
        
        // 执行分析并更新图表
        const stressData = calculateStressDistribution(
            elasticModulus,
            poissonRatio,
            aeroLoad,
            inertialLoad,
            gravityLoad
        );
        updateStressAnalysis(stressAnalysis, stressData);
    });
});

// 初始化所有图表
function initializeCharts() {
    // 翅膀形态分析图表
    const wingMorphologyCtx = document.getElementById('wingMorphologyChart').getContext('2d');
    charts.wingMorphology = new Chart(wingMorphologyCtx, {
        type: 'radar',
        data: {
            labels: ['展长', '翼面积', '展弦比', '前缘角度', '后缘曲率', '翼尖形状'],
            datasets: [{
                label: '当前设计',
                data: [85, 90, 75, 80, 85, 70],
                backgroundColor: 'rgba(76, 175, 80, 0.2)',
                borderColor: 'rgba(76, 175, 80, 1)',
                borderWidth: 2
            }, {
                label: '理想模型',
                data: [90, 95, 85, 85, 90, 80],
                backgroundColor: 'rgba(33, 150, 243, 0.2)',
                borderColor: 'rgba(33, 150, 243, 1)',
                borderWidth: 2
            }]
        },
        options: {
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });

    // 气动性能分析图表
    const aerodynamicsCtx = document.getElementById('aerodynamicsChart').getContext('2d');
    charts.aerodynamics = new Chart(aerodynamicsCtx, {
        type: 'line',
        data: {
            labels: ['0°', '5°', '10°', '15°', '20°', '25°', '30°'],
            datasets: [{
                label: '升力系数',
                data: [0, 0.5, 1.0, 1.5, 1.8, 1.6, 1.2],
                borderColor: 'rgba(76, 175, 80, 1)',
                tension: 0.4,
                fill: false
            }, {
                label: '阻力系数',
                data: [0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8],
                borderColor: 'rgba(244, 67, 54, 1)',
                tension: 0.4,
                fill: false
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });

    // 运动轨迹分析图表
    const motionCtx = document.getElementById('motionTrajectoryChart').getContext('2d');
    charts.motion = new Chart(motionCtx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: '翅尖轨迹',
                data: generateMotionData(),
                backgroundColor: 'rgba(156, 39, 176, 0.6)'
            }]
        },
        options: {
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'X轴位移 (mm)'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Y轴位移 (mm)'
                    }
                }
            }
        }
    });

    // 能量效率分析图表
    const energyCtx = document.getElementById('energyEfficiencyChart').getContext('2d');
    charts.energy = new Chart(energyCtx, {
        type: 'bar',
        data: {
            labels: ['动能', '势能', '弹性能', '热损耗', '空气阻力损耗'],
            datasets: [{
                label: '能量分布',
                data: [30, 25, 15, 20, 10],
                backgroundColor: [
                    'rgba(33, 150, 243, 0.6)',
                    'rgba(76, 175, 80, 0.6)',
                    'rgba(255, 193, 7, 0.6)',
                    'rgba(244, 67, 54, 0.6)',
                    'rgba(156, 39, 176, 0.6)'
                ]
            }]
        },
        options: {
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: '能量占比 (%)'
                    }
                }
            }
        }
    });
}

// 生成运动轨迹数据
function generateMotionData() {
    const data = [];
    for (let t = 0; t < Math.PI * 2; t += 0.1) {
        data.push({
            x: 50 * Math.cos(t),
            y: 30 * Math.sin(2 * t)
        });
    }
    return data;
}

// 初始化事件监听器
function initializeEventListeners() {
    // 视图切换按钮
    document.querySelectorAll('.view-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const view = e.currentTarget.dataset.view;
            switchView(view);
        });
    });

    // 分析工具按钮
    document.querySelectorAll('.tool-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const tool = e.currentTarget.dataset.tool;
            activateAnalysisTool(tool);
        });
    });

    // 导出按钮
    document.querySelectorAll('.export-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const type = e.currentTarget.dataset.type;
            exportData(type);
        });
    });

    // 图表控制按钮
    document.querySelectorAll('.chart-btn').forEach(btn => {
        btn.addEventListener('click', handleChartControl);
    });

    // 项目选择
    document.getElementById('projectSelect').addEventListener('change', handleProjectChange);

    // 自动更新按钮
    document.querySelector('[title="自动更新"]').addEventListener('click', toggleAutoUpdate);

    // 导出PDF按钮点击事件
    document.querySelector('[data-type="pdf"]').addEventListener('click', () => {
        showDialog(document.getElementById('exportPdfDialog'));
    });

    // 设置按钮点击事件
    document.querySelector('.view-option-btn[title="设置"]').addEventListener('click', () => {
        showDialog(document.getElementById('settingsDialog'));
    });

    // 设置标签页切换
    document.querySelectorAll('.settings-tabs .tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            // 移除所有活动状态
            document.querySelectorAll('.settings-tabs .tab-btn').forEach(b => {
                b.classList.remove('active');
            });
            // 添加当前活动状态
            e.target.classList.add('active');
            
            // 切换内容显示
            const tabId = e.target.dataset.tab;
            // TODO: 实现标签页内容切换
        });
    });

    // 导出PDF功能
    document.querySelector('#exportPdfDialog .export-btn').addEventListener('click', () => {
        // 收集导出设置
        const settings = {
            content: Array.from(document.querySelectorAll('#exportPdfDialog .checkbox-item input:checked')).map(cb => cb.parentElement.textContent.trim()),
            format: document.querySelector('#exportPdfDialog input[name="format"]:checked').value,
            options: {
                includePageNumbers: document.querySelector('#exportPdfDialog .checkbox-item input[value="pageNumbers"]').checked,
                includeTimestamp: document.querySelector('#exportPdfDialog .checkbox-item input[value="timestamp"]').checked,
                includeWatermark: document.querySelector('#exportPdfDialog .checkbox-item input[value="watermark"]').checked
            }
        };
        
        // TODO: 实现PDF导出逻辑
        console.log('Exporting PDF with settings:', settings);
        hideDialog(document.getElementById('exportPdfDialog'));
    });

    // 保存设置
    document.querySelector('#settingsDialog .save-btn').addEventListener('click', () => {
        // 收集设置
        const settings = {
            autoSave: document.querySelector('#settingsDialog select[name="autoSave"]').value,
            updateFrequency: document.querySelector('#settingsDialog select[name="updateFrequency"]').value,
            // 添加其他设置项...
        };
        
        // TODO: 实现设置保存逻辑
        console.log('Saving settings:', settings);
        hideDialog(document.getElementById('settingsDialog'));
    });

    // 仿生参数优化按钮
    document.getElementById('paramOptimizeBtn').addEventListener('click', () => {
        showDialog(document.getElementById('paramOptimizeDialog'));
    });

    // 飞行性能评估按钮
    document.getElementById('flightAnalysisBtn').addEventListener('click', () => {
        showDialog(document.getElementById('flightAnalysisDialog'));
    });

    // 结构强度分析按钮
    document.getElementById('strengthAnalysisBtn').addEventListener('click', () => {
        showDialog(document.getElementById('strengthAnalysisDialog'));
    });

    // 为每个对话框添加关闭按钮事件
    document.querySelectorAll('.dialog .close-btn').forEach(btn => {
        const dialog = btn.closest('.dialog');
        btn.addEventListener('click', () => hideDialog(dialog));
    });

    // 为每个对话框添加取消按钮事件
    document.querySelectorAll('.dialog .cancel-btn').forEach(btn => {
        const dialog = btn.closest('.dialog');
        btn.addEventListener('click', () => hideDialog(dialog));
    });

    // 点击对话框外部关闭
    document.querySelectorAll('.dialog').forEach(dialog => {
        dialog.addEventListener('click', (e) => {
            if (e.target === dialog) {
                hideDialog(dialog);
            }
        });
    });
}

// 初始化过滤器
function initializeFilters() {
    // 范围滑块值显示
    const rangeSlider = document.querySelector('.range-slider input');
    const rangeValue = document.querySelector('.range-value');
    
    rangeSlider.addEventListener('input', (e) => {
        rangeValue.textContent = `${e.target.value}%`;
        updateCharts();
    });

    // 其他过滤器
    document.querySelectorAll('.filter-select').forEach(select => {
        select.addEventListener('change', updateCharts);
    });
}

// 切换视图
function switchView(view) {
    const container = document.querySelector('.charts-container');
    document.querySelectorAll('.view-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-view="${view}"]`).classList.add('active');
    
    container.className = `charts-container view-${view}`;
    currentView = view;
    
    // 重新调整图表大小
    Object.values(charts).forEach(chart => chart.resize());
}

// 激活分析工具
function activateAnalysisTool(tool) {
    console.log(`Activating ${tool} analysis tool`);
    // TODO: 实现各种分析工具的功能
}

// 导出数据
function exportData(type) {
    console.log(`Exporting data as ${type}`);
    // TODO: 实现数据导出功能
}

// 处理图表控制
function handleChartControl(e) {
    const action = e.currentTarget.querySelector('i').className;
    const chartWrapper = e.currentTarget.closest('.chart-wrapper');
    
    if (action.includes('download')) {
        // 下载图表
        const canvas = chartWrapper.querySelector('canvas');
        const image = canvas.toDataURL('image/png');
        const link = document.createElement('a');
        link.download = 'chart.png';
        link.href = image;
        link.click();
    } else if (action.includes('expand')) {
        // 全屏显示图表
        chartWrapper.classList.toggle('fullscreen');
    } else if (action.includes('cog')) {
        // 显示图表设置
        console.log('Opening chart settings');
    }
}

// 处理项目变更
function handleProjectChange(e) {
    const projectId = e.target.value;
    if (projectId) {
        loadProjectData(projectId);
    }
}

// 加载项目数据
function loadProjectData(projectId) {
    console.log(`Loading data for project ${projectId}`);
    // TODO: 实现项目数据加载功能
}

// 更新图表
function updateCharts() {
    Object.values(charts).forEach(chart => {
        // 更新图表数据
        // TODO: 根据过滤器更新实际数据
        chart.update();
    });
}

// 切换自动更新
function toggleAutoUpdate(e) {
    const btn = e.currentTarget;
    if (autoUpdateInterval) {
        clearInterval(autoUpdateInterval);
        autoUpdateInterval = null;
        btn.classList.remove('active');
    } else {
        autoUpdateInterval = setInterval(updateCharts, 5000);
        btn.classList.add('active');
    }
}

// 响应窗口大小变化
window.addEventListener('resize', () => {
    Object.values(charts).forEach(chart => chart.resize());
});

// 显示对话框
function showDialog(dialog) {
    if (!dialog) return;
    
    // 重置对话框位置和状态
    dialog.style.display = 'flex';
    
    // 触发重排以启用动画
    void dialog.offsetWidth;
    
    // 显示对话框
    dialog.classList.add('show');
    
    // 添加关闭事件
    const closeBtn = dialog.querySelector('.close-btn');
    const cancelBtn = dialog.querySelector('.cancel-btn');
    
    const closeDialog = () => hideDialog(dialog);
    
    closeBtn.addEventListener('click', closeDialog);
    cancelBtn.addEventListener('click', closeDialog);
    
    // 点击背景关闭
    dialog.addEventListener('click', (e) => {
        if (e.target === dialog) {
            closeDialog();
        }
    });
    
    // 阻止冒泡
    dialog.querySelector('.dialog-content').addEventListener('click', (e) => {
        e.stopPropagation();
    });
}

// 隐藏对话框
function hideDialog(dialog) {
    if (!dialog) return;
    
    dialog.classList.remove('show');
    
    // 等待动画完成后隐藏
    setTimeout(() => {
        dialog.style.display = 'none';
    }, 300);
}

// 初始化优化结果预览图表
function initializeOptimizationCharts() {
    // 性能对比雷达图
    const performanceCtx = document.getElementById('performanceComparisonChart').getContext('2d');
    const performanceChart = new Chart(performanceCtx, {
        type: 'radar',
        data: {
            labels: ['升力', '能耗', '稳定性', '机动性', '结构强度'],
            datasets: [{
                label: '当前参数',
                data: [65, 70, 60, 75, 65],
                backgroundColor: 'rgba(76, 175, 80, 0.2)',
                borderColor: '#4CAF50',
                pointBackgroundColor: '#4CAF50',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#4CAF50'
            }, {
                label: '优化后',
                data: [85, 85, 80, 90, 80],
                backgroundColor: 'rgba(33, 150, 243, 0.2)',
                borderColor: '#2196F3',
                pointBackgroundColor: '#2196F3',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#2196F3'
            }]
        },
        options: {
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 20,
                        display: false
                    },
                    grid: {
                        color: '#e0e0e0'
                    },
                    angleLines: {
                        color: '#e0e0e0'
                    },
                    pointLabels: {
                        font: {
                            size: 12
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });

    // 优化趋势折线图
    const trendCtx = document.getElementById('optimizationTrendChart').getContext('2d');
    const trendChart = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: ['0%', '20%', '40%', '60%', '80%', '100%'],
            datasets: [{
                label: '性能指标',
                data: [60, 68, 75, 82, 88, 92],
                borderColor: '#2196F3',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        font: {
                            size: 12
                        }
                    }
                },
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 20,
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: '#e0e0e0'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });

    return { performanceChart, trendChart };
}

// 更新优化结果
function updateOptimizationResults(progress) {
    // 更新进度和性能提升显示
    const optimizationMetrics = document.querySelector('.optimization-metrics');
    if (optimizationMetrics) {
        const progressElement = optimizationMetrics.querySelector('strong:first-child');
        const performanceElement = optimizationMetrics.querySelector('strong:last-child');
        
        progressElement.textContent = `${Math.round(progress)}%`;
        const performanceIncrease = Math.round(progress * 0.35); // 示例：性能提升与进度相关
        performanceElement.textContent = `+${performanceIncrease}%`;
    }
}

// 更新图表数据
function updateCharts(charts) {
    // 这里可以根据实际参数计算新的数据
    const newPerformanceData = calculateNewPerformance();
    const newTrendData = calculateNewTrend();
    
    // 更新图表数据
    charts.performanceChart.data.datasets[1].data = newPerformanceData;
    charts.performanceChart.update();
    
    charts.trendChart.data.datasets[0].data = newTrendData;
    charts.trendChart.update();
}

// 示例：计算新的性能数据
function calculateNewPerformance() {
    // 这里应该根据实际参数进行计算
    return [85, 85, 80, 90, 80];
}

// 示例：计算新的趋势数据
function calculateNewTrend() {
    // 这里应该根据实际优化进度计算
    return [60, 68, 75, 82, 88, 92];
}

// 初始化飞行性能图表
function initializeFlightPerformanceChart() {
    const ctx = document.getElementById('flightPerformanceChart').getContext('2d');
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['0°', '5°', '10°', '15°', '20°', '25°', '30°'],
            datasets: [{
                label: '升力系数',
                data: [0, 0.5, 1.0, 1.5, 1.8, 1.6, 1.2],
                borderColor: '#4CAF50',
                backgroundColor: 'rgba(76, 175, 80, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6
            }, {
                label: '阻力系数',
                data: [0.1, 0.15, 0.2, 0.24, 0.3, 0.4, 0.5],
                borderColor: '#f44336',
                backgroundColor: 'rgba(244, 67, 54, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: '攻角 (°)',
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: '#e0e0e0'
                    }
                },
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: '系数值',
                        font: {
                            size: 12
                        }
                    },
                    grid: {
                        color: '#e0e0e0'
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        boxWidth: 12,
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                }
            }
        }
    });

    return chart;
}

// 更新性能指标
function updatePerformanceMetrics(data) {
    document.getElementById('liftCoeff').textContent = data.liftCoeff.toFixed(2);
    document.getElementById('dragCoeff').textContent = data.dragCoeff.toFixed(2);
    document.getElementById('liftDragRatio').textContent = data.liftDragRatio.toFixed(1);
}

// 计算性能数据（示例）
function calculatePerformance(airDensity, temperature, flightSpeed, angleOfAttack) {
    // 这里应该是实际的空气动力学计算
    // 这只是一个简化的示例
    const liftCoeff = 1.8 * Math.sin(angleOfAttack * Math.PI / 180);
    const dragCoeff = 0.24 + 0.1 * Math.sin(angleOfAttack * Math.PI / 180);
    const liftDragRatio = liftCoeff / dragCoeff;
    
    return {
        liftCoeff,
        dragCoeff,
        liftDragRatio
    };
}

// 初始化结构强度分析图表
function initializeStressAnalysis() {
    const chart = echarts.init(document.getElementById('stressDistributionChart'));
    
    // 定义翅膀轮廓的数据点（更接近真实蝴蝶翅膀形状）
    const wingShape = [
        [0, 0],   // 翅膀根部
        [1, 0.2], 
        [2, 0.8],
        [3, 1.2],
        [3.5, 1.5],
        [4, 1.6], // 翅膀最宽处
        [4.2, 1.4],
        [4.3, 1.0],
        [4.1, 0.6],
        [3.8, 0.3],
        [3, 0.1],
        [2, 0],
        [1, -0.1],
        [0, 0]    // 回到起点
    ];

    const option = {
        backgroundColor: '#fff',
        title: {
            text: '应力分布 (MPa)',
            left: '3%',
            top: '3%',
            textStyle: {
                fontSize: 14,
                color: '#666'
            }
        },
        tooltip: {
            trigger: 'item',
            formatter: function(params) {
                return `应力值: ${params.data[2].toFixed(1)} MPa`;
            }
        },
        grid: {
            left: '5%',
            right: '5%',
            top: '15%',
            bottom: '15%',
            containLabel: true
        },
        xAxis: {
            type: 'value',
            min: -0.5,
            max: 5,
            show: false
        },
        yAxis: {
            type: 'value',
            min: -0.5,
            max: 2,
            show: false
        },
        visualMap: {
            type: 'continuous',
            min: 0,
            max: 50,
            text: ['高', '低'],
            textStyle: {
                color: '#666'
            },
            inRange: {
                color: ['#52c41a', '#faad14', '#f5222d'].reverse()
            },
            calculable: false,
            dimension: 2,
            orient: 'horizontal',
            left: 'center',
            bottom: '5%',
            itemWidth: 15,
            itemHeight: 120,
        },
        series: [
            {
                type: 'custom',
                renderItem: function (params, api) {
                    const points = wingShape.map(function (item) {
                        return api.coord(item);
                    });
                    
                    return {
                        type: 'polygon',
                        shape: {
                            points: points
                        },
                        style: {
                            fill: api.visual('color'),
                            stroke: '#fff',
                            lineWidth: 1
                        }
                    };
                },
                data: wingShape.map(function (item, index) {
                    // 根据位置计算初始应力值
                    const distanceFromRoot = Math.sqrt(item[0] * item[0] + item[1] * item[1]);
                    const maxDistance = 4.2;
                    const stress = 50 * (1 - distanceFromRoot / maxDistance);
                    return [item[0], item[1], stress];
                }),
                emphasis: {
                    itemStyle: {
                        shadowBlur: 10,
                        shadowColor: 'rgba(0,0,0,0.3)'
                    }
                }
            }
        ]
    };
    
    chart.setOption(option);
    
    // 窗口大小改变时自动调整图表大小
    window.addEventListener('resize', () => {
        chart.resize();
    });
    
    return chart;
}

// 更新应力分析结果
function updateStressAnalysis(chart, elasticModulus, poissonRatio, loads) {
    const stressData = calculateStressDistribution(elasticModulus, poissonRatio, loads);
    const newOption = {
        series: [{
            data: stressData
        }]
    };
    chart.setOption(newOption);
}

// 计算应力分布
function calculateStressDistribution(elasticModulus, poissonRatio, loads) {
    const { aeroLoad, inertialLoad, gravityLoad } = loads;
    
    return wingShape.map(function (item) {
        const x = item[0];
        const y = item[1];
        
        // 计算到翅膀根部的距离
        const distanceFromRoot = Math.sqrt(x * x + y * y);
        const maxDistance = 4.2;
        
        // 基础应力值
        let stress = 50 * (1 - distanceFromRoot / maxDistance);
        
        // 根据载荷条件调整应力值
        if (!aeroLoad) stress *= 0.7;
        if (!inertialLoad) stress *= 0.8;
        if (!gravityLoad) stress *= 0.9;
        
        // 考虑材料属性
        stress *= (elasticModulus / 2.5) * (poissonRatio / 0.3);
        
        return [x, y, stress];
    });
} 
 