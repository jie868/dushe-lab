/**
 * 毒舌研究所 - 前端核心脚本
 * 单页应用，支持路由切换和5个工具模块
 */

// ============ 全局状态 ============
const state = {
    currentTool: 'chat',
    usesLeft: 3,
    isLoading: false,
    lastResult: ''
};

// 工具配置
const TOOLS = {
    chat: {
        name: '聊天记录鉴定师',
        icon: '💬',
        color: '#ff3366',
        api: '/api/analyze'
    },
    ex: {
        name: '前任审判官',
        icon: '⚖️',
        color: '#ff6b35',
        api: '/api/ex-trial'
    },
    wake: {
        name: '骂醒热线',
        icon: '⚡',
        color: '#ffdd00',
        api: '/api/wake-up'
    },
    work: {
        name: '职场话术翻译器',
        icon: '💼',
        color: '#00cc88',
        api: '/api/workplace-translate'
    },
    argue: {
        name: '吵架模拟器',
        icon: '🔥',
        color: '#cc33ff',
        api: '/api/argument'
    }
};

// ============ 初始化 ============
document.addEventListener('DOMContentLoaded', () => {
    initRouter();
    initEventListeners();
    loadStats();
    updateUsesDisplay();
});

// ============ 路由系统 ============
function initRouter() {
    // 监听hash变化
    window.addEventListener('hashchange', handleRouteChange);
    
    // 初始化路由
    handleRouteChange();
}

function handleRouteChange() {
    const hash = window.location.hash || '#chat';
    const tool = hash.replace('#', '') || 'chat';
    
    if (TOOLS[tool]) {
        showToolPage(tool);
    } else {
        showHomePage();
    }
}

function navigateTo(page) {
    if (page === 'home') {
        window.location.hash = '';
    } else {
        window.location.hash = page;
    }
}

function showHomePage() {
    state.currentTool = null;
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const homePage = document.getElementById('home-page');
    if (homePage) homePage.classList.add('active');
    
    // 隐藏底部栏
    document.querySelector('.bottom-bar')?.classList.add('hidden');
}

function showToolPage(tool) {
    state.currentTool = tool;
    const config = TOOLS[tool];
    
    // 隐藏首页，显示工具页
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const toolPage = document.getElementById('tool-page');
    if (toolPage) {
        toolPage.classList.add('active');
        
        // 设置工具颜色
        toolPage.style.setProperty('--tool-color', config.color);
        
        // 更新标题
        const titleEl = toolPage.querySelector('.tool-title');
        const subtitleEl = toolPage.querySelector('.tool-subtitle');
        if (titleEl) titleEl.textContent = config.name;
        if (subtitleEl) subtitleEl.textContent = getToolSubtitle(tool);
    }
    
    // 更新工具标签
    document.querySelectorAll('.tool-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tool === tool);
    });
    
    // 隐藏结果
    hideResult();
    
    // 显示底部栏
    document.querySelector('.bottom-bar')?.classList.remove('hidden');
}

function getToolSubtitle(tool) {
    const subtitles = {
        chat: '粘贴聊天记录，一眼看穿对方套路',
        ex: '让渣前任接受正义的审判',
        wake: '专治嘴硬和执迷不悟',
        work: '职场黑话翻译，秒懂潜台词',
        argue: '吵架没输过，全靠这些话术'
    };
    return subtitles[tool] || '';
}

// ============ 事件监听 ============
function initEventListeners() {
    // 工具卡片点击
    document.querySelectorAll('.tool-card').forEach(card => {
        card.addEventListener('click', () => {
            const tool = card.dataset.tool;
            if (tool) navigateTo(tool);
        });
    });
    
    // 工具标签切换
    document.querySelectorAll('.tool-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const tool = tab.dataset.tool;
            if (tool) navigateTo(tool);
        });
    });
    
    // 返回首页
    document.querySelector('.back-home')?.addEventListener('click', () => {
        navigateTo('home');
    });
    
    // 提交表单
    document.querySelector('.submit-btn')?.addEventListener('click', handleSubmit);
    
    // 分享按钮
    initShareButtons();
    
    // 输入框回车提交
    document.querySelectorAll('.form-textarea').forEach(textarea => {
        textarea.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                handleSubmit();
            }
        });
    });
}

// ============ 表单处理 ============
async function handleSubmit() {
    if (state.isLoading) return;
    
    const tool = state.currentTool;
    if (!tool) return;
    
    // 收集表单数据
    const formData = collectFormData(tool);
    
    // 验证
    if (!validateForm(tool, formData)) return;
    
    // 显示加载
    showLoading();
    
    try {
        const result = await callAPI(TOOLS[tool].api, formData);
        
        if (result.error) {
            showToast(result.error, 'error');
        } else {
            state.lastResult = result.result;
            state.usesLeft = result.uses_left;
            updateUsesDisplay();
            showResult(result.result);
        }
    } catch (error) {
        showToast('网络错误，请稍后重试', 'error');
        console.error(error);
    } finally {
        hideLoading();
    }
}

function collectFormData(tool) {
    const data = {
        content: '',
        mode: 'forward'
    };
    
    switch (tool) {
        case 'chat':
            data.content = document.getElementById('chat-content')?.value || '';
            data.relationship = document.getElementById('relationship')?.value || '朋友';
            break;
        case 'ex':
            data.content = document.getElementById('ex-content')?.value || '';
            data.style = document.querySelector('.option-btn.active[data-style]')?.dataset.style || 'normal';
            break;
        case 'wake':
            data.content = document.getElementById('wake-content')?.value || '';
            data.level = document.querySelector('.option-btn.active[data-level]')?.dataset.level || 'normal';
            break;
        case 'work':
            data.content = document.getElementById('work-content')?.value || '';
            data.mode = document.querySelector('.option-btn.active[data-mode]')?.dataset.mode || 'forward';
            break;
        case 'argue':
            data.content = document.getElementById('argue-content')?.value || '';
            data.style = document.querySelector('.option-btn.active[data-style]')?.dataset.style || 'toxic';
            break;
    }
    
    return data;
}

function validateForm(tool, data) {
    if (!data.content || data.content.trim().length < 5) {
        showToast('请输入内容，至少5个字', 'error');
        return false;
    }
    
    if (state.usesLeft <= 0) {
        showToast('使用次数已用完，请充值', 'error');
        return false;
    }
    
    return true;
}

// ============ API调用 ============
async function callAPI(endpoint, data) {
    const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });
    
    if (!response.ok) {
        if (response.status === 402) {
            throw new Error('使用次数已用完');
        }
        throw new Error('请求失败');
    }
    
    return response.json();
}

// ============ 结果展示 ============
function showResult(content) {
    const resultSection = document.querySelector('.result-section');
    const resultContent = document.querySelector('.result-content');
    
    if (resultSection && resultContent) {
        resultSection.classList.add('show');
        
        // 清空内容，准备打字机效果
        resultContent.innerHTML = '';
        
        // 滚动到结果区域
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        
        // 打字机效果
        typeWriter(resultContent, content);
    }
}

function hideResult() {
    const resultSection = document.querySelector('.result-section');
    if (resultSection) {
        resultSection.classList.remove('show');
    }
}

// ============ 打字机效果（核心功能）============
function typeWriter(element, text, speed = 30) {
    let i = 0;
    
    // 添加光标
    const cursor = document.createElement('span');
    cursor.className = 'typing-cursor';
    
    function type() {
        if (i < text.length) {
            // 处理HTML标签
            if (text.charAt(i) === '<') {
                // 找到标签结束
                const closeIndex = text.indexOf('>', i);
                if (closeIndex !== -1) {
                    element.innerHTML = text.substring(0, closeIndex + 1);
                    i = closeIndex + 1;
                }
            } else {
                element.textContent = text.substring(0, i + 1);
                element.appendChild(cursor);
                i++;
            }
            
            // 滚动到底部
            element.parentElement?.scrollIntoView({ behavior: 'smooth', block: 'end' });
            
            // 根据字符类型调整速度
            let delay = speed;
            const char = text.charAt(i - 1);
            if (char === '\n') delay = speed * 3;
            else if ('。！？：；'.includes(char)) delay = speed * 4;
            else if (',，、'.includes(char)) delay = speed * 2;
            
            setTimeout(type, delay);
        } else {
            // 打字完成，移除光标
            setTimeout(() => {
                cursor.remove();
            }, 2000);
        }
    }
    
    type();
}

// ============ 加载状态 ============
function showLoading() {
    state.isLoading = true;
    const overlay = document.querySelector('.loading-overlay');
    if (overlay) {
        overlay.classList.add('show');
    }
    document.querySelector('.submit-btn')?.setAttribute('disabled', 'true');
}

function hideLoading() {
    state.isLoading = false;
    const overlay = document.querySelector('.loading-overlay');
    if (overlay) {
        overlay.classList.remove('show');
    }
    document.querySelector('.submit-btn')?.removeAttribute('disabled');
}

// ============ Toast提示 ============
function showToast(message, type = 'info') {
    // 移除现有toast
    document.querySelectorAll('.toast').forEach(t => t.remove());
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    // 显示动画
    setTimeout(() => toast.classList.add('show'), 10);
    
    // 3秒后隐藏
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ============ 统计数据 ============
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        const statsEl = document.querySelector('.stats-number');
        if (statsEl && data.total_uses) {
            statsEl.textContent = formatNumber(data.total_uses);
        }
    } catch (error) {
        console.error('加载统计数据失败:', error);
    }
}

function formatNumber(num) {
    if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万';
    }
    return num.toLocaleString();
}

// ============ 使用次数 ============
async function updateUsesDisplay() {
    try {
        const response = await fetch('/api/user');
        const data = await response.json();
        state.usesLeft = data.free_uses || 0;
    } catch (error) {
        console.error('加载使用次数失败:', error);
    }
    
    const usesCountEl = document.querySelector('.uses-count');
    if (usesCountEl) {
        usesCountEl.textContent = state.usesLeft;
    }
}

// ============ 分享功能 ============
function initShareButtons() {
    document.querySelectorAll('.share-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const platform = btn.dataset.platform;
            handleShare(platform);
        });
    });
}

async function handleShare(platform) {
    const content = state.lastResult || document.querySelector('.result-content')?.textContent || '';
    const title = TOOLS[state.currentTool]?.name || '毒舌研究所';
    
    switch (platform) {
        case 'wechat':
            // 提示长按复制
            showToast('请点击右上角分享', 'info');
            if (navigator.share) {
                try {
                    await navigator.share({
                        title: title,
                        text: content.substring(0, 100) + '...'
                    });
                } catch (e) {}
            }
            break;
            
        case 'weibo':
            const weiboUrl = `https://service.weibo.com/share/share.php?title=${encodeURIComponent(content.substring(0, 140))}`;
            window.open(weiboUrl, '_blank');
            break;
            
        case 'qq':
            const qqUrl = `https://connect.qq.com/widget/shareqq/index.html?url=${encodeURIComponent(window.location.href)}&title=${encodeURIComponent(title)}&desc=${encodeURIComponent(content.substring(0, 100))}`;
            window.open(qqUrl, '_blank');
            break;
            
        case 'copy':
            await copyToClipboard(content);
            break;
            
        case 'save':
            await saveAsImage();
            break;
    }
    
    // 记录分享（获取奖励）
    try {
        await fetch('/api/share', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ platform })
        });
        
        // 更新使用次数
        state.usesLeft++;
        updateUsesDisplay();
        showToast('分享成功，解锁1次免费使用！', 'success');
    } catch (error) {
        console.error('分享记录失败:', error);
    }
}

async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showToast('已复制到剪贴板', 'success');
    } catch (error) {
        // 降级方案
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast('已复制到剪贴板', 'success');
    }
}

async function saveAsImage() {
    showToast('图片生成中...', 'info');
    
    // 使用html2canvas（需要引入库）
    const resultCard = document.querySelector('.result-card');
    if (!resultCard) {
        showToast('生成失败', 'error');
        return;
    }
    
    // 简单提示（完整实现需要引入html2canvas）
    showToast('长按结果内容保存图片', 'info');
}

// ============ 选项卡切换 ============
document.addEventListener('click', (e) => {
    // 选项按钮切换
    if (e.target.classList.contains('option-btn') && !e.target.classList.contains('active')) {
        const group = e.target.closest('.option-group');
        if (group) {
            group.querySelectorAll('.option-btn').forEach(btn => btn.classList.remove('active'));
            e.target.classList.add('active');
        }
    }
});

// ============ 微信浏览器兼容 ============
function isWeChatBrowser() {
    return /MicroMessenger/.test(navigator.userAgent);
}

// 禁用不兼容的API警告
if (isWeChatBrowser()) {
    console.log('微信浏览器环境');
}

// ============ 导出 ============
window.DuShuApp = {
    navigateTo,
    showToast,
    typeWriter,
    state
};
