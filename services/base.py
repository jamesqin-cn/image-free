"""图片生成抽象基类 — 定义统一接口，各模型实现此接口"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class ImageGenerator(ABC):
    """图片生成抽象基类"""

    @abstractmethod
    async def generate(self, prompt: str, size: str) -> str:
        """
        生成图片，返回图片 URL（同步 API）或 task_id 前缀（异步 API）。

        Args:
            prompt: 图片描述
            size: 分辨率，如 "1024x1024"

        Returns:
            图片 URL，或以 "task:" 开头的字符串表示异步任务
        """
        ...

    @abstractmethod
    async def poll(self, task_id: str) -> dict:
        """
        轮询异步任务状态。

        Args:
            task_id: 异步任务 ID

        Returns:
            {"status": "completed"/"failed"/"processing", "image_url": ..., "error": ...}
        """
        ...
