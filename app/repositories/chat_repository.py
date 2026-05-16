# 将问答记录存入数据库，以备查询
import chromadb
from chromadb.config import Settings

# 初始化Chroma客户端
client = chromadb.PersistentClient(
    path="./chroma_db"  # 数据库文件保存位置
)

# 创建或获取集合
collection = client.get_or_create_collection(name="chat_records")

def save_chat_record(user_prompt: str, ai_response: str):
    """
    将用户提问和AI回复保存到Chroma数据库中
    :param user_prompt: 用户提问
    :param ai_response: AI回复
    """
    collection.add(
        documents=[user_prompt],
        metadatas=[{"response": ai_response}],
        ids=[str(len(collection.peek()["ids"]))]
    )