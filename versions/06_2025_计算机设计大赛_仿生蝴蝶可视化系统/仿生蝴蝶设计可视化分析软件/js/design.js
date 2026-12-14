let scene, camera, renderer, controls;
let butterflyWings, butterflyBody;
let wingGeometry, bodyGeometry;

document.addEventListener('DOMContentLoaded', () => {
    // 检查THREE是否正确加载
    if (typeof THREE === 'undefined') {
        console.error('THREE.js not loaded!');
        return;
    }

    // 检查OrbitControls是否可用
    if (typeof THREE.OrbitControls === 'undefined') {
        console.error('OrbitControls not loaded!');
        return;
    }

    init3DScene();
    animate();
    initializeDialogs();
});

// 初始化设计工具
function initializeDesignTools() {
    const toolButtons = document.querySelectorAll('.tool-btn');
    
    toolButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // 移除其他工具的激活状态
            toolButtons.forEach(b => b.classList.remove('active'));
            // 激活当前工具
            btn.classList.add('active');
            // 更新鼠标指针样式
            updateCursorStyle(btn.title);
            // 更新状态栏
            updateStatusBar(btn.title);
        });
    });
}

// 初始化面板
function initializePanels() {
    // 参数面板切换
    const parameterToggle = document.querySelector('.parameter-panel .panel-toggle');
    const parameterPanel = document.querySelector('.parameter-panel');
    
    parameterToggle.addEventListener('click', () => {
        parameterPanel.classList.toggle('collapsed');
        parameterToggle.querySelector('i').classList.toggle('fa-chevron-right');
        parameterToggle.querySelector('i').classList.toggle('fa-chevron-left');
    });

    // 属性面板切换
    const propertiesToggle = document.querySelector('.properties-panel .panel-toggle');
    const propertiesPanel = document.querySelector('.properties-panel');
    
    propertiesToggle.addEventListener('click', () => {
        propertiesPanel.classList.toggle('collapsed');
        propertiesToggle.querySelector('i').classList.toggle('fa-chevron-left');
        propertiesToggle.querySelector('i').classList.toggle('fa-chevron-right');
    });
}

// 初始化3D场景
function init3DScene() {
    const container = document.getElementById('design-canvas');
    if (!container) {
        console.error('Canvas container not found!');
        return;
    }
    
    try {
        // 创建场景
        scene = new THREE.Scene();
        scene.background = new THREE.Color(0xf5f5f5);

        // 创建相机
        camera = new THREE.PerspectiveCamera(75, container.clientWidth / container.clientHeight, 0.1, 1000);
        camera.position.set(0, 50, 200);

        // 创建渲染器
        renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(container.clientWidth, container.clientHeight);
        renderer.shadowMap.enabled = true;
        container.appendChild(renderer.domElement);

        // 添加环境光和方向光
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
        scene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight.position.set(50, 50, 50);
        directionalLight.castShadow = true;
        scene.add(directionalLight);

        // 添加网格地面
        const gridHelper = new THREE.GridHelper(200, 20, 0x888888, 0xcccccc);
        scene.add(gridHelper);

        // 添加坐标轴
        const axesHelper = new THREE.AxesHelper(100);
        scene.add(axesHelper);

        // 创建轨道控制器
        controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;

        // 窗口大小调整处理
        window.addEventListener('resize', onWindowResize, false);

        // 初始化其他组件
        initializeDesignTools();
        initializePanels();
        initializeViewControls();
        initializeParameters();
        initializeProperties();
        updateStatusBar();
        
        // 创建蝴蝶组件
        createButterflyWings();
        createButterflyBody();

    } catch (error) {
        console.error('Error initializing 3D scene:', error);
    }
}

// 创建蝴蝶翅膀
function createButterflyWings() {
    // 创建翅膀形状
    const shape = new THREE.Shape();
    
    // 定义翅膀轮廓点（使用贝塞尔曲线创建更自然的形状）
    shape.moveTo(0, 0);
    shape.bezierCurveTo(20, 20, 40, 30, 60, 40);
    shape.bezierCurveTo(80, 45, 90, 40, 100, 30);
    shape.bezierCurveTo(90, 20, 80, 10, 60, 0);
    shape.bezierCurveTo(40, -10, 20, -20, 0, 0);

    // 创建翅膀几何体
    const geometry = new THREE.ShapeGeometry(shape);
    const material = new THREE.MeshPhysicalMaterial({
        color: 0x4CAF50,
        metalness: 0.1,
        roughness: 0.5,
        transparent: true,
        opacity: 0.8,
        side: THREE.DoubleSide
    });

    // 创建左右翅膀
    const leftWing = new THREE.Mesh(geometry, material);
    const rightWing = new THREE.Mesh(geometry, material.clone());

    // 设置翅膀位置和旋转
    leftWing.position.set(-10, 0, 0);
    rightWing.position.set(10, 0, 0);
    rightWing.scale.x = -1; // 镜像右翅膀

    // 创建翅膀组
    butterflyWings = new THREE.Group();
    butterflyWings.add(leftWing);
    butterflyWings.add(rightWing);

    // 添加翅膀纹理
    addWingPatterns(leftWing, rightWing);

    scene.add(butterflyWings);
}

// 添加翅膀纹理
function addWingPatterns(leftWing, rightWing) {
    const textureLoader = new THREE.TextureLoader();
    
    // 加载纹理贴图（这里需要准备一张翅膀纹理图）
    textureLoader.load('textures/butterfly_pattern.jpg', (texture) => {
        leftWing.material.map = texture;
        rightWing.material.map = texture.clone();
        leftWing.material.needsUpdate = true;
        rightWing.material.needsUpdate = true;
    });
}

// 创建蝴蝶身体
function createButterflyBody() {
    // 创建身体几何体
    bodyGeometry = new THREE.CylinderGeometry(2, 1, 40, 8);
    const bodyMaterial = new THREE.MeshPhongMaterial({
        color: 0x333333,
    });

    butterflyBody = new THREE.Mesh(bodyGeometry, bodyMaterial);
    butterflyBody.rotation.x = Math.PI / 2;
    scene.add(butterflyBody);

    // 添加触角
    const antennaeGeometry = new THREE.CylinderGeometry(0.2, 0.1, 15, 4);
    const antennaeMaterial = new THREE.MeshPhongMaterial({
        color: 0x333333,
    });

    const leftAntenna = new THREE.Mesh(antennaeGeometry, antennaeMaterial);
    const rightAntenna = new THREE.Mesh(antennaeGeometry, antennaeMaterial);

    leftAntenna.position.set(-2, 15, -15);
    rightAntenna.position.set(2, 15, -15);
    leftAntenna.rotation.x = -Math.PI / 4;
    rightAntenna.rotation.x = -Math.PI / 4;

    scene.add(leftAntenna);
    scene.add(rightAntenna);
}

// 动画循环
function animate() {
    requestAnimationFrame(animate);
    
    if (controls) {
        controls.update();
    }
    
    if (renderer && scene && camera) {
        renderer.render(scene, camera);
    }
}

// 窗口大小调整处理
function onWindowResize() {
    const container = document.getElementById('design-canvas');
    if (camera && renderer && container) {
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    }
}

// 初始化视图控制
function initializeViewControls() {
    const viewButtons = document.querySelectorAll('.view-btn');
    const viewOptions = document.querySelectorAll('.view-option');
    
    // 视图切换
    viewButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            viewButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            changeView(btn.title);
        });
    });

    // 视图选项
    viewOptions.forEach(option => {
        option.addEventListener('click', () => {
            option.classList.toggle('active');
            updateViewOption(option.title);
        });
    });
}

// 初始化参数控制
function initializeParameters() {
    const parameterInputs = document.querySelectorAll('.parameter-item input, .parameter-item select');
    
    parameterInputs.forEach(input => {
        input.addEventListener('change', () => {
            updateDesign(input.parentElement.querySelector('label').textContent, input.value);
        });

        // 为数字输入添加步进按钮
        if (input.type === 'number') {
            input.addEventListener('wheel', (e) => {
                e.preventDefault();
                const step = parseFloat(input.step) || 1;
                if (e.deltaY < 0) {
                    input.value = parseFloat(input.value) + step;
                } else {
                    input.value = parseFloat(input.value) - step;
                }
                input.dispatchEvent(new Event('change'));
            });
        }
    });
}

// 初始化属性控制
function initializeProperties() {
    const propertyInputs = document.querySelectorAll('.property-item input, .property-item select');
    
    propertyInputs.forEach(input => {
        input.addEventListener('change', () => {
            updateProperty(input.parentElement.querySelector('label').textContent, input.value);
        });

        // 特殊处理颜色选择器
        if (input.type === 'color') {
            input.addEventListener('input', () => {
                updateProperty('颜色', input.value);
            });
        }

        // 特殊处理滑块
        if (input.type === 'range') {
            input.addEventListener('input', () => {
                updateProperty('透明度', input.value);
            });
        }
    });
}

// 更新设计参数
function updateDesign(parameter, value) {
    switch(parameter) {
        case '翼展(mm)':
            if (butterflyWings) {
                const scale = value / 200; // 基准翼展为200mm
                butterflyWings.scale.set(scale, scale, 1);
            }
            break;
        case '翼弦长(mm)':
            if (butterflyWings) {
                const scale = value / 80; // 基准翼弦长为80mm
                butterflyWings.scale.y = scale;
            }
            break;
        case '扭转角(°)':
            if (butterflyWings) {
                const angle = (value * Math.PI) / 180;
                butterflyWings.rotation.y = angle;
            }
            break;
        case '最大厚度(%)':
            // 更新翅膀厚度
            break;
    }
    console.log(`更新设计参数: ${parameter} = ${value}`);
}

// 更新属性
function updateProperty(property, value) {
    switch(property) {
        case '颜色':
            if (butterflyWings) {
                butterflyWings.children.forEach(wing => {
                    wing.material.color.setStyle(value);
                });
            }
            break;
        case '透明度':
            if (butterflyWings) {
                butterflyWings.children.forEach(wing => {
                    wing.material.opacity = value / 100;
                });
            }
            break;
    }
    console.log(`更新属性: ${property} = ${value}`);
}

// 更新视图
function changeView(viewType) {
    switch(viewType) {
        case '透视图':
            camera.position.set(0, 0, 200);
            break;
        case '俯视图':
            camera.position.set(0, 200, 0);
            camera.lookAt(0, 0, 0);
            break;
        case '侧视图':
            camera.position.set(200, 0, 0);
            camera.lookAt(0, 0, 0);
            break;
        case '前视图':
            camera.position.set(0, 0, 200);
            camera.lookAt(0, 0, 0);
            break;
    }
    controls.update();
}

// 更新视图选项
function updateViewOption(option) {
    switch(option) {
        case '网格显示':
            scene.traverse(object => {
                if (object.isGridHelper) {
                    object.visible = !object.visible;
                }
            });
            break;
        case '着色模式':
            butterflyWings.children.forEach(wing => {
                wing.material.wireframe = !wing.material.wireframe;
            });
            break;
    }
}

// 更新鼠标指针样式
function updateCursorStyle(tool) {
    const container = document.getElementById('design-canvas');
    switch (tool) {
        case '选择工具':
            container.style.cursor = 'default';
            break;
        case '移动工具':
            container.style.cursor = 'move';
            break;
        case '缩放工具':
            container.style.cursor = 'zoom-in';
            break;
        case '旋转工具':
            container.style.cursor = 'grab';
            break;
        case '绘制曲线':
            container.style.cursor = 'crosshair';
            break;
        default:
            container.style.cursor = 'default';
    }
}

// 更新状态栏
function updateStatusBar(status = '就绪') {
    const statusText = document.querySelector('.status-item span');
    statusText.textContent = status;
}

// 画布事件处理
function handleCanvasMouseDown(e) {
    const container = e.target;
    container.setAttribute('data-dragging', 'true');
    container.setAttribute('data-x', e.clientX);
    container.setAttribute('data-y', e.clientY);
}

function handleCanvasMouseMove(e) {
    const container = e.target;
    if (container.getAttribute('data-dragging') === 'true') {
        const dx = e.clientX - parseInt(container.getAttribute('data-x'));
        const dy = e.clientY - parseInt(container.getAttribute('data-y'));
        
        // 更新坐标显示
        const coordsDisplay = document.querySelector('.status-item:nth-child(3) span');
        coordsDisplay.textContent = `坐标: ${dx}, ${dy}, 0`;
        
        container.setAttribute('data-x', e.clientX);
        container.setAttribute('data-y', e.clientY);
    }
}

function handleCanvasMouseUp(e) {
    const container = e.target;
    container.setAttribute('data-dragging', 'false');
}

function handleCanvasWheel(e) {
    e.preventDefault();
    const scale = e.deltaY < 0 ? 1.1 : 0.9;
    
    // 更新比例显示
    const scaleDisplay = document.querySelector('.status-item:nth-child(2) span');
    const currentScale = parseFloat(scaleDisplay.textContent.split(':')[1]);
    scaleDisplay.textContent = `比例: ${(currentScale * scale).toFixed(2)}`;
}

// 添加快捷键支持
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey) {
        switch (e.key) {
            case 'z':
                if (e.shiftKey) {
                    // Ctrl/Cmd + Shift + Z: 重做
                    console.log('重做');
                } else {
                    // Ctrl/Cmd + Z: 撤销
                    console.log('撤销');
                }
                break;
            case 's':
                // Ctrl/Cmd + S: 保存
                e.preventDefault();
                console.log('保存设计');
                break;
            case '+':
                // Ctrl/Cmd + +: 放大
                e.preventDefault();
                console.log('放大视图');
                break;
            case '-':
                // Ctrl/Cmd + -: 缩小
                e.preventDefault();
                console.log('缩小视图');
                break;
        }
    }
});

// 对话框控制
function initializeDialogs() {
    const dialogs = {
        wingDesign: document.getElementById('wingDesignDialog'),
        structureAnalysis: document.getElementById('structureAnalysisDialog'),
        motionSimulation: document.getElementById('motionSimulationDialog'),
        optimization: document.getElementById('optimizationDialog')
    };

    // 按钮点击事件
    document.getElementById('wingDesignBtn').addEventListener('click', () => {
        showDialog(dialogs.wingDesign);
    });

    document.getElementById('structureAnalysisBtn').addEventListener('click', () => {
        showDialog(dialogs.structureAnalysis);
    });

    document.getElementById('motionSimulationBtn').addEventListener('click', () => {
        showDialog(dialogs.motionSimulation);
    });

    document.getElementById('optimizationBtn').addEventListener('click', () => {
        showDialog(dialogs.optimization);
    });

    // 为所有对话框添加关闭功能
    document.querySelectorAll('.dialog').forEach(dialog => {
        // 关闭按钮
        dialog.querySelector('.close-btn').addEventListener('click', () => {
            hideDialog(dialog);
        });

        // 取消按钮
        dialog.querySelector('.cancel-btn').addEventListener('click', () => {
            hideDialog(dialog);
        });

        // 点击对话框外部关闭
        dialog.addEventListener('click', (e) => {
            if (e.target === dialog) {
                hideDialog(dialog);
            }
        });
    });

    // 处理各个对话框的确认按钮
    if (dialogs.wingDesign) {
        dialogs.wingDesign.querySelector('.apply-btn').addEventListener('click', () => {
            applyWingDesign();
            hideDialog(dialogs.wingDesign);
        });
    }

    if (dialogs.structureAnalysis) {
        dialogs.structureAnalysis.querySelector('.analyze-btn').addEventListener('click', () => {
            performStructureAnalysis();
            hideDialog(dialogs.structureAnalysis);
        });
    }

    if (dialogs.motionSimulation) {
        dialogs.motionSimulation.querySelector('.simulate-btn').addEventListener('click', () => {
            startMotionSimulation();
            hideDialog(dialogs.motionSimulation);
        });
    }

    if (dialogs.optimization) {
        dialogs.optimization.querySelector('.apply-btn').addEventListener('click', () => {
            applyOptimizationSuggestions();
            hideDialog(dialogs.optimization);
        });
    }
}

function showDialog(dialog) {
    dialog.style.display = 'flex';
    // 触发重绘
    void dialog.offsetWidth;
    dialog.classList.add('show');
}

function hideDialog(dialog) {
    dialog.classList.remove('show');
    // 等待过渡动画完成后隐藏
    setTimeout(() => {
        dialog.style.display = 'none';
    }, 300);
}

// 功能实现
function applyWingDesign() {
    const length = document.getElementById('wingLength').value;
    const width = document.getElementById('wingWidth').value;
    const material = document.getElementById('materialType').value;
    
    // 实现翅膀设计更新逻辑
    console.log('Applying wing design:', { length, width, material });
    // TODO: 更新3D模型
}

function performStructureAnalysis() {
    const loadType = document.getElementById('loadType').value;
    const stressDisplay = document.getElementById('stressDisplay').value;
    
    // 实现结构分析逻辑
    console.log('Performing structure analysis:', { loadType, stressDisplay });
    // TODO: 显示分析结果
}

function startMotionSimulation() {
    const frequency = document.getElementById('flapFrequency').value;
    const angle = document.getElementById('flapAngle').value;
    
    // 实现运动仿真逻辑
    console.log('Starting motion simulation:', { frequency, angle });
    // TODO: 开始动画模拟
}

function applyOptimizationSuggestions() {
    // 实现优化建议应用逻辑
    console.log('Applying optimization suggestions');
    // TODO: 应用优化建议到模型
} 