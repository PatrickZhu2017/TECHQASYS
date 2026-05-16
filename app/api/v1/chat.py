# 接收用户提问的API接口
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import logging

from app.services import get_completion
from app.utils.reme_client import ReMeClient, SaveRecordToReMe
from app.repositories.chat_repository import save_chat_record

router = APIRouter()

templates = Jinja2Templates(directory="frontend")

@router.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request
    )

@router.post("/")
async def chat_api(request: Request, background_tasks: BackgroundTasks):
    # 1. 基础校验与参数获取
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="缺少用户标识")
    
    data = await request.json()
    message = data.get("message")
    if not message:
        raise HTTPException(status_code=400, detail="请输入问题")
    
    print(f"用户[{user_id}]提问:", message)
    
    try:
        try:
            # 2. 从ReMe获取历史记录
            reme_client = ReMeClient()
            history = await reme_client.get_history(user_id)
            context = "\n".join([f"Q: {item['question']}\nA: {item['answer']}" for item in history])
            full_prompt = f"{context}\n\nQ: {message}\nA:"
        except Exception as e:
            logging.error(f"获取历史记录失败: {e}")
            full_prompt = message  # 降级处理
        
        # 3. 流式生成器
        async def event_generator():
            nonlocal full_prompt  # 如果需要在内部修改外部变量可加，这里仅读取
            response = get_completion(full_prompt)
            answer_str = ""
            
            print('AI回答: 开始流式输出')
            
            # 针对 AIMessage 对象的流式模拟（只遍历一次！）
            if hasattr(response, "content") and isinstance(response.content, str):
                for char in response.content:
                    answer_str += char
                    # yield 把字推给前端，实现流式效果
                    yield char 
                    print(char, end="", flush=True) # 后端控制台同步打印
            else:
                # 兜底逻辑
                chunk_message = str(response)
                answer_str += chunk_message
                yield chunk_message
            
            print("\nAI回答结束")

            # 4. 生成器执行完毕后，将写入记忆/保存历史记录扔给后台完成
            background_tasks.add_task(SaveRecordToReMe, user_id, message, answer_str)
            background_tasks.add_task(save_chat_record, message, answer_str)

        # 5. 返回流式响应
        return StreamingResponse(event_generator(), media_type="text/event-stream")

    finally:
        # 确保关闭客户端连接
        await reme_client.close()
