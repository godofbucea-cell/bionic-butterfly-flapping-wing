document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    const switchBtns = document.querySelectorAll('.switch-btn');
    const passwordToggles = document.querySelectorAll('.toggle-password');

    // 切换登录/注册表单
    switchBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const formToShow = btn.dataset.form;
            
            if (formToShow === 'login') {
                registerForm.classList.add('hidden');
                loginForm.classList.remove('hidden');
            } else {
                loginForm.classList.add('hidden');
                registerForm.classList.remove('hidden');
            }
        });
    });

    // 密码显示切换
    passwordToggles.forEach(toggle => {
        toggle.addEventListener('click', () => {
            const input = toggle.previousElementSibling;
            if (input.type === 'password') {
                input.type = 'text';
                toggle.classList.remove('fa-eye-slash');
                toggle.classList.add('fa-eye');
            } else {
                input.type = 'password';
                toggle.classList.remove('fa-eye');
                toggle.classList.add('fa-eye-slash');
            }
        });
    });

    // 登录表单提交
    loginForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const username = document.getElementById('loginUsername').value;
        const password = document.getElementById('loginPassword').value;
        const rememberMe = document.getElementById('rememberMe').checked;

        // 这里添加登录验证逻辑
        if (validateLogin(username, password)) {
            // 保存记住我的状态
            if (rememberMe) {
                localStorage.setItem('rememberedUser', username);
            } else {
                localStorage.removeItem('rememberedUser');
            }

            // 保存登录状态
            localStorage.setItem('currentUser', username);
            window.location.href = 'home.html';
        }
    });

    // 注册表单提交
    registerForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const username = document.getElementById('registerUsername').value;
        const email = document.getElementById('registerEmail').value;
        const password = document.getElementById('registerPassword').value;
        const confirmPassword = document.getElementById('confirmPassword').value;

        if (validateRegistration(username, email, password, confirmPassword)) {
            // 这里添加注册逻辑
            showMessage('注册成功！请登录您的账号', 'success');
            // 切换到登录表单
            registerForm.classList.add('hidden');
            loginForm.classList.remove('hidden');
        }
    });

    // 检查是否有记住的用户
    const rememberedUser = localStorage.getItem('rememberedUser');
    if (rememberedUser) {
        document.getElementById('loginUsername').value = rememberedUser;
        document.getElementById('rememberMe').checked = true;
    }
});

function validateLogin(username, password) {
    if (!username || !password) {
        showMessage('请填写用户名和密码', 'error');
        return false;
    }
    // 这里添加更多登录验证逻辑
    return true;
}

function validateRegistration(username, email, password, confirmPassword) {
    if (!username || !email || !password || !confirmPassword) {
        showMessage('请填写所有必填字段', 'error');
        return false;
    }

    if (password !== confirmPassword) {
        showMessage('两次输入的密码不一致', 'error');
        return false;
    }

    if (password.length < 6) {
        showMessage('密码长度至少为6个字符', 'error');
        return false;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        showMessage('请输入有效的电子邮箱地址', 'error');
        return false;
    }

    return true;
}

function showMessage(message, type) {
    const messageBox = document.createElement('div');
    messageBox.className = `message ${type}`;
    messageBox.textContent = message;
    
    document.body.appendChild(messageBox);
    
    setTimeout(() => {
        messageBox.classList.add('show');
    }, 10);

    setTimeout(() => {
        messageBox.classList.remove('show');
        setTimeout(() => {
            messageBox.remove();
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
`;
document.head.appendChild(style); 