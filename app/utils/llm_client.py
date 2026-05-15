"""
================================================================================
模型配置文件 (models.py)
    1. 定义各种AI模型的名称和参数
    2. 提供获取模型客户端的函数
    3. 支持多个AI平台（阿里云、DeepSeek、腾讯混元等）
    4. 调用前必须设置相关环境变量 DASHSCOPE_API_KEY 或 DEEPSEEK_API_KEY
================================================================================
"""

# =============================================================================
# 第一部分：阿里云通义千问模型配置
# =============================================================================

# 环境变量名称，用于存储阿里云的API Key
# 使用环境变量而不是直接写在代码中，更加安全
ALI_TONGYI_API_KEY_OS_VAR_NAME = "DASHSCOPE_API_KEY"

# 阿里云百炼平台的API地址
# compatible-mode/v1 表示兼容OpenAI的API格式
ALI_TONGYI_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# 各种模型的名称定义
# 这些名称是阿里云平台上模型的标识符

# 对话模型（用于回答问题）
ALI_TONGYI_MAX_MODEL = "qwen3.5-flash"           # 最大版本
ALI_TONGYI_FLASH_MODEL = "qwen3.5-flash"         # 最大版本
ALI_TONGYI_TURBO_MODEL = "qwen3.5-flash"         # 轻量版（默认使用）

# DeepSeek系列模型（通过阿里云调用）
ALI_TONGYI_DEEPSEEK_R1 = "deepseek-r1"           # DeepSeek R1
ALI_TONGYI_DEEPSEEK_R10528 = "deepseek-r1-0528"  # DeepSeek R1 0528版本
ALI_TONGYI_DEEPSEEK_V3 = "deepseek-v3"           # DeepSeek V3

# 推理模型（擅长逻辑推理）
ALI_TONGYI_REASONER_MODEL = "qvq-max-latest"

# 文本向量化模型（用于生成Embedding）
ALI_TONGYI_EMBEDDING_V3 = "text-embedding-v3"    # V3版本
ALI_TONGYI_EMBEDDING_V4 = "text-embedding-v4"    # V4版本（默认使用）


# =============================================================================
# 第五部分：本地Ollama模型配置
# =============================================================================
LOCALCHATAI_API_KEY_OS_VAR_NAME = ""
LOCALCHATAI_RUL = "http://host.docker.internal:11434/v1"
LOCALCHATAI_MODEL = "deepseek-r1:1.5b"


# =============================================================================
# 第二部分：DeepSeek模型配置
# =============================================================================

# DeepSeek官方平台的环境变量名
DEEPSEEK_API_KEY_OS_VAR_NAME = "DEEPSEEK_API_KEY"

# DeepSeek官方API地址
DEEPSEEK_URL = "https://api.deepseek.com/v1"

# DeepSeek模型名称
DEEPSEEK_CHAT_MODEL = "deepseek-chat"           # 对话模型
DEEPSEEK_REASONER_MODEL = "deepseek-reasoner"   # 推理模型


# =============================================================================
# 第四部分：导入必要的库
# =============================================================================

import os  # 用于读取环境变量

# LangChain相关库
# LangChain是一个AI应用开发框架，提供统一的接口调用各种模型
from langchain_openai import ChatOpenAI  # LangChain的OpenAI格式聊天模型
from openai import OpenAI  # OpenAI官方客户端（兼容格式）

# 阿里云Embedding模型（LangChain封装）
from langchain_community.embeddings import DashScopeEmbeddings
from pydantic import SecretStr

# =============================================================================
# 第五部分：获取模型客户端的函数
# =============================================================================
# 获取原生的OpenAI格式客户端
# 更灵活，直接控制请求参数
def get_normal_client(
    api_key=os.getenv(ALI_TONGYI_API_KEY_OS_VAR_NAME),
    base_url=ALI_TONGYI_URL,
    verbose=False,
    debug=False
):
    # 是否输出调试信息（基本信息）
    if verbose:
        print(f"连接平台: {base_url}")
    
    # 是否输出详细调试信息（包括API Key）
    if debug:
        print(f"连接平台: {base_url}, API Key: {api_key}")
    
    # 创建并返回OpenAI客户端
    # api_key: 身份验证密钥
    # base_url: API服务器地址
    return OpenAI(api_key=api_key, base_url=base_url)


# 通过LangChain获取模型客户端
# LangChain: 更方便，提供高级功能（如链式调用、记忆等）
def get_lc_model_client(
    api_key=os.getenv(ALI_TONGYI_API_KEY_OS_VAR_NAME),
    base_url=ALI_TONGYI_URL,
    model=ALI_TONGYI_TURBO_MODEL,
    temperature=0.7,
    verbose=False,
    debug=False
):
    if verbose:
        print(f"平台: {base_url}, 模型: {model}, 温度: {temperature}")
    
    if debug:
        print(f"平台: {base_url}, 模型: {model}, 温度: {temperature}, Key: {api_key}")
        
    secure_api_key = SecretStr(api_key) if api_key else None

    # 创建LangChain的ChatOpenAI对象
    return ChatOpenAI(
        api_key=secure_api_key,
        base_url=base_url,
        model=model,
        temperature=temperature,
        extra_body={"enable_thinking": False}  # 关闭思考过程输出
    )


# 获取阿里云DeepSeek模型客户端（LangChain版）
def get_ali_model_client(
    model=ALI_TONGYI_FLASH_MODEL,
    temperature=0.7,
    verbose=False,
    debug=False
):
    return get_lc_model_client(
        api_key=os.getenv(ALI_TONGYI_API_KEY_OS_VAR_NAME),
        base_url=ALI_TONGYI_URL,
        model=model,
        temperature=temperature,
        verbose=verbose,
        debug=debug
    )


# 获取DeepSeek官方平台客户端（LangChain版）
def get_ds_model_client(
    model=DEEPSEEK_CHAT_MODEL,
    temperature=0.7,
    verbose=False,
    debug=False
):
    return get_lc_model_client(
        api_key=os.getenv(DEEPSEEK_API_KEY_OS_VAR_NAME),
        base_url=DEEPSEEK_URL,
        model=model,
        temperature=temperature,
        verbose=verbose,
        debug=debug
    )


# 获取阿里云文本向量化模型，返回LangChain封装的DashScopeEmbeddings对象
def get_ali_embeddings(model=ALI_TONGYI_EMBEDDING_V3):
    return DashScopeEmbeddings(
        model=model,
        dashscope_api_key=os.getenv(ALI_TONGYI_API_KEY_OS_VAR_NAME)
    )



# 同时获取大模型客户端和Embedding模型客户端
def get_llm():
    return get_chat_model(), get_embedding_model()


# 获取大模型客户端
def get_chat_model():
    return get_ali_model_client()


# 获取Embedding模型客户端
def get_embedding_model():
    return get_ali_embeddings()