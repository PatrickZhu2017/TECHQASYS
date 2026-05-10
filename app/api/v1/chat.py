# 接收用户提问的API接口
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services import get_completion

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
    data = await request.json()
    message = data.get("message")
    print("用户提问:", message)

    # 检查问题是否为空
    if not message:
        raise HTTPException(status_code=400, detail="请输入问题")
    
    response = get_completion(message)    
    print('AI回答:', response)

    return {
        "response": response
    }