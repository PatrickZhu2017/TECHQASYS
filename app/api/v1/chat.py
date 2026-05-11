# 接收用户提问的API接口
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import logging

from app.services import get_completion
from app.utils.reme_client import ReMeClient

router = APIRouter()

templates = Jinja2Templates(directory="frontend")

@router.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request
    )


@router.post("/")
async def chat_api(request: Request):
    # 从Cookie获取用户ID
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="缺少用户标识")
    
    # 解析请求数据
    data = await request.json()
    message = data.get("message")
    if not message:
        raise HTTPException(status_code=400, detail="请输入问题")
    
    print(f"用户[{user_id}]提问:", message)
    
    # 初始化ReMe客户端
    reme_client = ReMeClient()
    try:
        # 获取历史记录并构建完整提示
        try:
            history = await reme_client.get_history(user_id)
            
            # 将历史记录格式化为上下文
            context = "\n".join([
                f"Q: {item['question']}\nA: {item['answer']}"
                for item in history
            ])
            full_prompt = f"{context}\n\nQ: {message}\nA:"
        except Exception as e:
            logging.error(f"获取历史记录失败: {e}")
            full_prompt = message  # 降级处理
        
        # 调用LLM生成回答
        try:
            response = get_completion(full_prompt)
            print('AI回答:', response)
            
            # 确保响应转换为字符串
            answer_str = str(response)
        except Exception as e:
            logging.error(f"LLM调用失败: {e}")
            raise HTTPException(status_code=500, detail="生成回答失败")
        
        # 保存问答记录
        try:
            await reme_client.save_record(user_id, message, answer_str)
        except Exception as e:
            logging.error(f"保存记录失败: {e}")
            # 不阻断主流程，仅记录错误
        
        return {"response": response}
    finally:
        # 确保关闭客户端连接
        await reme_client.close()