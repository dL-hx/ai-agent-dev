"""大模型调用封装，各章示例复用。

优先读取当前项目的 DASHSCOPE_* 变量，同时兼容 OPENAI_* 形式的配置。
"""

from __future__ import annotations

import os
from typing import Iterator

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_client() -> OpenAI:
    api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit(
            "缺少大模型密钥：请复制 .env.example 为 .env 并填入密钥后再运行。"
        )
    return OpenAI(
        api_key=api_key,
        base_url=os.getenv("DASHSCOPE_BASE_URL") or os.getenv("OPENAI_BASE_URL"),
    )


def get_model() -> str:
    return os.getenv("DASHSCOPE_MODEL") or os.getenv("OPENAI_MODEL", "qwen-flash")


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
