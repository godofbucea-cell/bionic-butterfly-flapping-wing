document.addEventListener('DOMContentLoaded', () => {
    // 初始化功能模块事件
    initializeFeatureCards();
    
    // 初始化项目预览图片
    initializeProjectPreviews();
    
    // 初始化快速操作面板
    initializeQuickActions();
    
    // 初始化教程卡片
    initializeTutorials();

    // 显示用户名
    const userNameElement = document.getElementById('userName');
    if (userNameElement) {
        const userName = localStorage.getItem('currentUser');
        userNameElement.textContent = userName || '用户';
    }
});

function initializeFeatureCards() {
    // 模板按钮点击事件
    const templateBtn = document.querySelector('.template-btn');
    if (templateBtn) {
        templateBtn.addEventListener('click', () => {
            showTemplateDialog();
        });
    }

    // 性能对比按钮点击事件
    const compareBtn = document.querySelector('.compare-btn');
    if (compareBtn) {
        compareBtn.addEventListener('click', () => {
            showCompareDialog();
        });
    }

    // 模拟按钮点击事件
    const simulateBtn = document.querySelector('.simulate-btn');
    if (simulateBtn) {
        simulateBtn.addEventListener('click', () => {
            startSimulation();
        });
    }

    // 优化按钮点击事件
    const optimizeBtn = document.querySelector('.optimize-btn');
    if (optimizeBtn) {
        optimizeBtn.addEventListener('click', () => {
            startOptimization();
        });
    }
}

function initializeProjectPreviews() {
    // 处理预览图片加载错误
    document.querySelectorAll('.project-preview img').forEach(img => {
        img.onerror = function() {
            this.src = 'assets/placeholder.jpg';
        };
    });

    // 项目卡片点击事件
    document.querySelectorAll('.project-card').forEach(card => {
        card.addEventListener('click', () => {
            const projectId = card.dataset.projectId;
            openProject(projectId);
        });
    });
}

function initializeQuickActions() {
    // 导入模型
    const importBtn = document.querySelector('.action-item:nth-child(1)');
    if (importBtn) {
        importBtn.addEventListener('click', () => {
            importModel();
        });
    }

    // 上传数据
    const uploadBtn = document.querySelector('.action-item:nth-child(2)');
    if (uploadBtn) {
        uploadBtn.addEventListener('click', () => {
            uploadData();
        });
    }

    // 分享项目
    const shareBtn = document.querySelector('.action-item:nth-child(3)');
    if (shareBtn) {
        shareBtn.addEventListener('click', () => {
            shareProject();
        });
    }

    // 帮助中心
    const helpBtn = document.querySelector('.action-item:nth-child(4)');
    if (helpBtn) {
        helpBtn.addEventListener('click', () => {
            openHelpCenter();
        });
    }
}

function initializeTutorials() {
    // 教程卡片点击事件
    document.querySelectorAll('.tutorial-card').forEach(card => {
        card.addEventListener('click', () => {
            const tutorialTitle = card.querySelector('h4').textContent;
            openTutorial(tutorialTitle);
        });
    });
}

// 功能实现函数
function showTemplateDialog() {
    // 显示模板选择对话框
    showMessage('模板选择功能即将推出', 'info');
}

function showCompareDialog() {
    // 显示性能对比对话框
    showMessage('性能对比功能即将推出', 'info');
}

function startSimulation() {
    const dialogHTML = `
        <div class="dialog-overlay" id="simulationDialog">
            <div class="dialog">
                <div class="dialog-header">
                    <h2 class="dialog-title">气动模拟</h2>
                    <button class="dialog-close">&times;</button>
                </div>
                <div class="dialog-content">
                    <div class="dialog-section">
                        <h3 class="dialog-section-title">模拟参数设置</h3>
                        <div class="parameter-grid">
                            <div class="parameter-item">
                                <div class="parameter-label">风速</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="10">
                                    <span class="parameter-unit">m/s</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">攻角</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="15">
                                    <span class="parameter-unit">°</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">空气密度</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="1.225">
                                    <span class="parameter-unit">kg/m³</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">温度</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="20">
                                    <span class="parameter-unit">℃</span>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="status-section" style="display: none;">
                        <div class="status-header">
                            <div class="status-icon">
                                <i class="fas fa-cog fa-spin"></i>
                            </div>
                            <h3 class="status-title">模拟进度</h3>
                        </div>
                        <div class="progress-bar">
                            <div class="progress-fill"></div>
                        </div>
                        <div class="status-text">正在初始化模拟环境...</div>
                    </div>
                </div>
                <div class="dialog-footer">
                    <button class="dialog-btn secondary" onclick="closeDialog('simulationDialog')">取消</button>
                    <button class="dialog-btn primary" onclick="runSimulation()">开始模拟</button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', dialogHTML);
    setTimeout(() => {
        document.getElementById('simulationDialog').classList.add('show');
    }, 10);
}

function startOptimization() {
    const dialogHTML = `
        <div class="dialog-overlay" id="optimizationDialog">
            <div class="dialog">
                <div class="dialog-header">
                    <h2 class="dialog-title">智能优化</h2>
                    <button class="dialog-close">&times;</button>
                </div>
                <div class="dialog-content">
                    <div class="dialog-section">
                        <h3 class="dialog-section-title">优化目标设置</h3>
                        <div class="parameter-grid">
                            <div class="parameter-item">
                                <div class="parameter-label">升力系数目标</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="1.5">
                                    <span class="parameter-unit">-</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">阻力系数限制</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="0.1">
                                    <span class="parameter-unit">-</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">翼展范围</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="200">
                                    <span class="parameter-unit">mm</span>
                                </div>
                            </div>
                            <div class="parameter-item">
                                <div class="parameter-label">重量限制</div>
                                <div class="parameter-value">
                                    <input type="number" class="parameter-input" value="50">
                                    <span class="parameter-unit">g</span>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="status-section" style="display: none;">
                        <div class="status-header">
                            <div class="status-icon">
                                <i class="fas fa-magic"></i>
                            </div>
                            <h3 class="status-title">优化进度</h3>
                        </div>
                        <div class="progress-bar">
                            <div class="progress-fill"></div>
                        </div>
                        <div class="status-text">正在进行参数优化...</div>
                    </div>
                </div>
                <div class="dialog-footer">
                    <button class="dialog-btn secondary" onclick="closeDialog('optimizationDialog')">取消</button>
                    <button class="dialog-btn primary" onclick="runOptimization()">开始优化</button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', dialogHTML);
    setTimeout(() => {
        document.getElementById('optimizationDialog').classList.add('show');
    }, 10);
}

// 关闭对话框
function closeDialog(dialogId) {
    const dialog = document.getElementById(dialogId);
    dialog.classList.remove('show');
    setTimeout(() => {
        dialog.remove();
    }, 300);
}

// 运行模拟
function runSimulation() {
    const dialog = document.getElementById('simulationDialog');
    const statusSection = dialog.querySelector('.status-section');
    const progressFill = dialog.querySelector('.progress-fill');
    const statusText = dialog.querySelector('.status-text');
    const footer = dialog.querySelector('.dialog-footer');

    // 显示进度区域
    statusSection.style.display = 'block';
    footer.style.display = 'none';

    // 模拟进度
    let progress = 0;
    const interval = setInterval(() => {
        progress += 5;
        progressFill.style.width = `${progress}%`;
        
        if (progress < 30) {
            statusText.textContent = '正在初始化模拟环境...';
        } else if (progress < 60) {
            statusText.textContent = '正在计算气动参数...';
        } else if (progress < 90) {
            statusText.textContent = '生成模拟结果...';
        } else {
            statusText.textContent = '模拟完成！';
        }

        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(() => {
                closeDialog('simulationDialog');
                showMessage('模拟完成，正在跳转到结果页面...', 'success');
            }, 500);
        }
    }, 100);
}

// 运行优化
function runOptimization() {
    const dialog = document.getElementById('optimizationDialog');
    const statusSection = dialog.querySelector('.status-section');
    const progressFill = dialog.querySelector('.progress-fill');
    const statusText = dialog.querySelector('.status-text');
    const footer = dialog.querySelector('.dialog-footer');

    // 显示进度区域
    statusSection.style.display = 'block';
    footer.style.display = 'none';

    // 模拟进度
    let progress = 0;
    const interval = setInterval(() => {
        progress += 4;
        progressFill.style.width = `${progress}%`;
        
        if (progress < 30) {
            statusText.textContent = '正在分析当前设计...';
        } else if (progress < 60) {
            statusText.textContent = '优化设计参数...';
        } else if (progress < 90) {
            statusText.textContent = '验证优化结果...';
        } else {
            statusText.textContent = '优化完成！';
        }

        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(() => {
                closeDialog('optimizationDialog');
                showMessage('优化完成，性能提升30%', 'success');
            }, 500);
        }
    }, 100);
}

function importModel() {
    // 创建文件输入元素
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.stl,.obj,.fbx';
    input.onchange = (e) => {
        const file = e.target.files[0];
        if (file) {
            showMessage(`正在导入模型: ${file.name}`, 'success');
            // 这里添加文件处理逻辑
        }
    };
    input.click();
}

function uploadData() {
    // 创建文件输入元素
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv,.xlsx,.json';
    input.multiple = true;
    input.onchange = (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            showMessage(`已选择 ${files.length} 个文件准备上传`, 'success');
            // 这里添加文件上传逻辑
        }
    };
    input.click();
}

function shareProject() {
    // 显示分享对话框
    showMessage('分享功能即将推出', 'info');
}

function openHelpCenter() {
    // 打开帮助中心
    window.open('help.html', '_blank');
}

function openProject(projectId) {
    // 打开项目
    window.location.href = `design.html?project=${projectId}`;
}

function openTutorial(tutorialTitle) {
    // 打开教程
    showMessage(`正在加载教程: ${tutorialTitle}`, 'info');
    // 这里添加教程加载逻辑
}

function showMessage(message, type = 'info') {
    // 创建消息元素
    const messageElement = document.createElement('div');
    messageElement.className = `message ${type}`;
    messageElement.textContent = message;
    
    // 添加到页面
    document.body.appendChild(messageElement);
    
    // 显示动画
    setTimeout(() => {
        messageElement.classList.add('show');
    }, 10);

    // 自动移除
    setTimeout(() => {
        messageElement.classList.remove('show');
        setTimeout(() => {
            messageElement.remove();
        }, 300);
    }, 3000);
}

// 添加消息样式
const style = document.createElement('style');
style.textContent = `
    .message {
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        border-radius: 8px;
        color: white;
        font-size: 14px;
        transform: translateX(150%);
        transition: transform 0.3s ease;
        z-index: 1000;
    }

    .message.show {
        transform: translateX(0);
    }

    .message.success {
        background-color: #4CAF50;
    }

    .message.error {
        background-color: #f44336;
    }

    .message.info {
        background-color: #2196F3;
    }
`;
document.head.appendChild(style); 