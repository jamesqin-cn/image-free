"""工厂 — 根据配置选择对应的图片生成器"""

from __future__ import annotations

from services.base import ImageGenerator
from services.agnes import AgnesImageGenerator
from config import get_api_key, get_base_url, get_model


def get_generator() -> ImageGenerator:
    """根据配置的模型名称返回对应的生成器实例"""
    model = get_model()
    api_key = get_api_key()
    base_url = get_base_url()

    if "agnes" in model.lower():
        return AgnesImageGenerator(api_key, base_url, model)
    # 未来扩展:
    # elif "midjourney" in model.lower():
    #     return MidjourneyGenerator(api_key, base_url)
    # elif "dall-e" in model.lower():
    #     return DALLGenerator(api_key, base_url, model)
    # else:
    #     raise ValueError(f"Unknown image model: {model}")
