# 与大模型交互，生成回答
from app.utils import get_llm, get_chat_model, get_embedding_model


# AI模型调用函数
def get_completion(prompt):
    # 构建消息格式（OpenAI标准格式）
    # role="user" 表示这是用户的消息
    messages = [{"role": "user", "content": prompt}]
    
    # 获取AI客户端
    client = get_chat_model()
    
    # 调用API生成回答
    response = client.invoke(messages, temperature=0, stream=True)

    # 从响应中提取AI的回答文本
    # response.choices[0] 是第一个回答选项
    return response