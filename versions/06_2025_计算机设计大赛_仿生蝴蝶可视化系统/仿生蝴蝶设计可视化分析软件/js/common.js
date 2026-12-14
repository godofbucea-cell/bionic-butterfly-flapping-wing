document.addEventListener('DOMContentLoaded', () => {
    createHeader();
    initializeNavigation();
});

function createHeader() {
    const headerHTML = `
        <header class="header">
            <div class="header-container">
                <div class="logo-section">
                    <a href="home.html" class="logo-wrapper">
                        <svg class="logo" viewBox="0 0 24 24">
                            <path d="M12,2L9.7,4.3l2.3,2.3L14.3,4.3L12,2z M7.5,5.5L4,9l3.5,3.5L11,9L7.5,5.5z M16.5,5.5L13,9l3.5,3.5L20,9L16.5,5.5z 
                                   M12,10.5l-2.3,2.3l2.3,2.3l2.3-2.3L12,10.5z M7.5,15.5L4,19l3.5,3.5L11,19L7.5,15.5z M16.5,15.5L13,19l3.5,3.5L20,19L16.5,15.5z"/>
                        </svg>
                        <span class="logo-text">仿生蝴蝶设计可视化分析软件</span>
                    </a>
                </div>

                <nav class="nav-section">
                    <ul class="nav-links">
                        <li><a href="home.html" class="nav-link">
                            <i class="fas fa-home"></i>
                            <span>首页</span>
                        </a></li>
                        <li><a href="design.html" class="nav-link">
                            <i class="fas fa-pencil-ruler"></i>
                            <span>仿生蝴蝶设计</span>
                        </a></li>
                        <li><a href="visualization.html" class="nav-link">
                            <i class="fas fa-chart-line"></i>
                            <span>分析可视化</span>
                        </a></li>
                        <li><a href="settings.html" class="nav-link">
                            <i class="fas fa-cog"></i>
                            <span>参数设置</span>
                        </a></li>
                    </ul>
                </nav>

                <div class="user-section">
                    <div class="user-info">
                        <div class="user-avatar"></div>
                        <span>用户名</span>
                    </div>
                    <button class="logout-btn" id="logoutBtn">
                        <i class="fas fa-sign-out-alt"></i>
                        退出
                    </button>
                </div>
            </div>
        </header>
    `;

    document.body.insertAdjacentHTML('afterbegin', headerHTML);
}

function initializeNavigation() {
    // 设置当前页面的导航项为激活状态
    const currentPage = window.location.pathname.split('/').pop() || 'home.html';
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPage) {
            link.classList.add('active');
        }
    });

    // 设置用户信息
    const userAvatar = document.querySelector('.user-avatar');
    const userName = document.querySelector('.user-info span');
    const currentUser = localStorage.getItem('currentUser') || '用户';
    userAvatar.textContent = currentUser.charAt(0);
    userName.textContent = currentUser;

    // 退出登录功能
    document.getElementById('logoutBtn').addEventListener('click', () => {
        if (confirm('确定要退出登录吗？')) {
            localStorage.removeItem('currentUser');
            localStorage.removeItem('rememberedUser');
            window.location.href = 'login.html';
        }
    });
}
