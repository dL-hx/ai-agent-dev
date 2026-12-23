"""大模型调用封装,各章示例复用。

优先读取当前项目的 DASHSCOPE_* 变量,同时兼容 OPENAI_* 形式的配置。
"""

from __future__ import annotations

import os
from typing import Iterator

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_client() -> OpenAI:
    zhipu_key = os.getenv("ZHIPU_API_KEY")
    dashscope_key = os.getenv("DASHSCOPE_API_KEY")
    api_key = zhipu_key or dashscope_key

    if not api_key:
        raise SystemExit(
            "缺少大模型密钥：请在 .env 中填入 ZHIPU_API_KEY 或 DASHSCOPE_API_KEY。"
        )

    if zhipu_key:
        base_url = os.getenv("ZHIPU_BASE_URL")
    else:
        base_url = (
            os.getenv("DASHSCOPE_BASE_URL")
        )

    return OpenAI(
        api_key=api_key,
        base_url=base_url,
    )


def get_model() -> str:
    if os.getenv("ZHIPU_API_KEY"):
        return os.getenv("ZHIPU_MODEL") or "glm-4.1-flash"
    return os.getenv("DASHSCOPE_MODEL") or "qwen-flash"


def chat(messages: list[dict], temperature: float = 0.3, **kwargs) -> str:
    client = get_client()
    response = client.chat.completions.create(
        model=get_model(),
        messages=messages,
        temperature=temperature,
        **kwargs,
    )
    return response.choices[0].message.content or ""


def chat_stream(messages: list[dict], temperature: float = 0.3) -> Iterator[str]:
    client = get_client()
    stream = client.chat.completions.create(
        model=get_model(),
        messages=messages,
        temperature=temperature,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta
