// 生成设备唯一ID
function generateDeviceId() {
    const components = [
        navigator.userAgent,
        navigator.languages.join(','),
        new Date().getTimezoneOffset(),
        screen.width + 'x' + screen.height,
        navigator.hardwareConcurrency || 'unknown'
    ];
    
    // 使用SHA-256生成哈希
    const data = new TextEncoder().encode(components.join('|'));
    return crypto.subtle.digest('SHA-256', data)
        .then(hash => {
            const hex = Array.from(new Uint8Array(hash))
                .map(b => b.toString(16).padStart(2, '0'))
                .join('');
            return hex.substr(0, 16); // 取前16位作为设备ID
        });
}

// 设置cookie
function setCookie(name, value, days) {
    const d = new Date();
    d.setTime(d.getTime() + (days * 24 * 60 * 60 * 1000));
    const expires = "expires=" + d.toUTCString();
    document.cookie = name + "=" + value + ";" + expires + ";path=/";
}

// 初始化设备ID
document.addEventListener('DOMContentLoaded', async () => {
    if (!document.cookie.includes('user_id=')) {
        try {
            const deviceId = await generateDeviceId();
            setCookie('user_id', deviceId, 365);
            console.log('已创建用户ID:', deviceId);
        } catch (error) {
            // 降级方案：使用随机UUID
            const fallbackId = crypto.randomUUID();
            setCookie('user_id', fallbackId, 365);
            console.warn('设备ID生成失败，使用随机ID:', fallbackId);
        }
    }
});

// 获取DOM元素
const chatMessages = document.getElementById('chatMessages');
const userInput = document.getElementById('userInput');
const sendButton = document.getElementById('sendButton');
const newChatBtn = document.getElementById('newChatBtn');
const historyItems = document.querySelectorAll('.history-item');
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.querySelector('.sidebar');
const attachBtn = document.getElementById('attachBtn');
const fileUploadArea = document.getElementById('fileUploadArea');

// 自动调整文本域高度
userInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight > 200 ? 200 : this.scrollHeight) + 'px';
});

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    sendButton.disabled = true;
    // 添加用户消息到聊天容器
    addUserMessage(text);
    // 清空输入框并重置高度
    userInput.value = '';
    userInput.style.height = 'auto';

    // 显示打字指示器
    showTypingIndicator();
    let outputDiv;
    function addMessageToDiv(text, outputDiv) {
        if (outputDiv == null) {
            hideTypingIndicator();
            outputDiv = addAIMessage(text);
        }
        else {
            outputDiv.innerText += text;
        }
        return outputDiv;
    }

    try {
        // 发起 fetch 请求
        const response = await fetch('/app/v1/chat/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        
        // 获取读取器
        const reader = response.body.getReader();
        // 创建文本解码器
        const decoder = new TextDecoder("utf-8");

        // 循环读取数据
        while (true) {
            const { done, value } = await reader.read();
            
            if (done) {
                break; // 后端传输完毕
            }
            
            // 解码后端传来的二进制数据块并渲染到页面
            const chunk = decoder.decode(value, { stream: true });
            outputDiv = addMessageToDiv(chunk, outputDiv);
            
            // 自动滚动到底部
            scrollToBottom();
        }
    } catch (error) {
        console.error("流式请求失败:", error);
        addMessageToDiv("[请求出错]", outputDiv);
    }
}

// 添加用户消息
function addUserMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = text;
    
    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'avatar user-avatar';
    avatarDiv.innerHTML = '<i class="fas fa-user"></i>';
    
    messageDiv.appendChild(contentDiv);
    messageDiv.appendChild(avatarDiv);
    chatMessages.appendChild(messageDiv);
    
    scrollToBottom();
}

// 添加AI消息
function addAIMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message ai-message';
    
    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'avatar ai-avatar';
    avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = text;
    
    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    return contentDiv;
}

// 显示打字指示器
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message ai-message';
    typingDiv.id = 'typingIndicator';
    
    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'avatar ai-avatar';
    avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'typing-indicator';
    contentDiv.innerHTML = `
        <div class="dot"></div>
        <div class="dot"></div>
        <div class="dot"></div>
    `;
    
    typingDiv.appendChild(avatarDiv);
    typingDiv.appendChild(contentDiv);
    chatMessages.appendChild(typingDiv);
    
    scrollToBottom();
}

// 隐藏打字指示器
function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// 滚动到底部
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// 切换侧边栏显示/隐藏
menuToggle.addEventListener('click', () => {
    sidebar.classList.toggle('active');
});

// 新建对话
newChatBtn.addEventListener('click', () => {
    // 清空聊天记录
    while(chatMessages.children.length > 0) {
        if(!chatMessages.lastChild.id.includes('typing')) {
            chatMessages.removeChild(chatMessages.lastChild);
        } else {
            break;
        }
    }
    
    // 更新侧边栏活动状态
    document.querySelectorAll('.history-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // 创建新的历史记录项
    const newHistoryItem = document.createElement('div');
    newHistoryItem.className = 'history-item active';
    newHistoryItem.innerHTML = `
        <i class="fas fa-comment"></i>
        <span>新的对话</span>
    `;
    document.querySelector('.history-list').prepend(newHistoryItem);
    
    scrollToBottom();
});

// 历史记录项点击事件
historyItems.forEach(item => {
    item.addEventListener('click', () => {
        document.querySelectorAll('.history-item').forEach(i => {
            i.classList.remove('active');
        });
        item.classList.add('active');
        
        // 这里可以加载对应的对话历史
        const chatTitle = document.querySelector('.chat-title');
        chatTitle.textContent = item.querySelector('span').textContent;
    });
});

// 上传文件按钮事件
attachBtn.addEventListener('click', () => {
    alert('文件上传功能将在实际应用中实现');
});

// 回车键发送消息
userInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// 初始化滚动到底部
scrollToBottom();