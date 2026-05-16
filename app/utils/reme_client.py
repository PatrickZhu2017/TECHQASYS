import httpx
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

async def SaveRecordToReMe(userId: str, sQuestion: str, sAnswer: str):
    try :
        reme_client = ReMeClient()
        await reme_client.save_record(user_id=userId, question=sQuestion, answer=sAnswer)
    finally:
        await reme_client.close() # 确保关闭客户端连接

class ReMeClient:
    def __init__(self, base_url="http://localhost:8002"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def get_history(self, user_id: str) -> list:
        """获取用户历史问答记录"""
        try:
            response = await self.client.get(
                f"{self.base_url}/history",
                params={"user_id": user_id}
            )
            response.raise_for_status()
            return response.json()
        except httpx.RequestError as e:
            logging.error(f"ReMe历史记录请求失败: {e}")
            raise
        except httpx.HTTPStatusError as e:
            logging.error(f"ReMe历史记录错误响应: {e.response.text}")
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def save_record(self, user_id: str, question: str, answer: str) -> bool:
        """保存问答记录到ReMe"""
        try:
            response = await self.client.post(
                f"{self.base_url}/record",
                json={
                    "user_id": user_id,
                    "question": question,
                    "answer": answer
                }
            )
            response.raise_for_status()
            return True
        except httpx.RequestError as e:
            logging.error(f"ReMe记录保存请求失败: {e}")
            return False
        except httpx.HTTPStatusError as e:
            logging.error(f"ReMe记录保存错误响应: {e.response.text}")
            return False
    
    async def close(self):
        await self.client.aclose()