from pydantic import BaseModel

class Question(BaseModel):
    content: str
    user_id: str # 方便归档和追溯

class Answer(BaseModel):
    content: str
    question_id: str # 如果有 ID 的话

class ChatResponse(BaseModel):
    answer: str