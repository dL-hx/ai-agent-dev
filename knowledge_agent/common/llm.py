import os
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

# 将来改造 ：防止每次调用都会新建客户端。
def get_llm_client() -> OpenAI:
    return OpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url=os.getenv("DASHSCOPE_BASE_URL"),
    )

