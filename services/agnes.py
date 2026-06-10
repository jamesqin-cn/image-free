"""Agnes Image 2.1 Flash 图片生成实现"""

from __future__ import annotations

import logging

import aiohttp

from services.base import ImageGenerator

logger = logging.getLogger("image_gen.agnes")

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=120)


class AgnesImageGenerator(ImageGenerator):
    """Agnes Image 2.1 Flash 实现"""

    def __init__(self, api_key: str, base_url: str, model: str = "agnes-image-2.1-flash"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    async def generate(self, prompt: str, size: str) -> str:
        """
        Agnes Image 2.1 Flash 是同步 API，直接返回图片结果。
        参数：model, prompt, size（必需），extra_body.response_format = "url"
        响应：data[0].url
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "size": size,
            "extra_body": {"response_format": "url"},
        }

        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=True)) as session:
            async with session.post(
                f"{self.base_url}/images/generations",
                headers=self.headers,
                json=payload,
                timeout=REQUEST_TIMEOUT,
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if "data" in data and len(data["data"]) > 0:
                        result = data["data"][0]
                        if result.get("url"):
                            return result["url"]
                        if result.get("b64_json"):
                            return f"data:image/png;base64,{result['b64_json']}"
                    raise ValueError("Unexpected response format")
                error_msg = await resp.text()
                logger.error("Agnes API error: %d %s", resp.status, error_msg)
                raise Exception(f"Agnes API error: {resp.status} {error_msg}")

    async def poll(self, task_id: str) -> dict:
        """Agnes Image 2.1 Flash 是同步 API，不支持异步轮询"""
        return {"status": "failed", "error": "此模型不支持异步轮询"}


async def enhance_prompt(prompt: str) -> str:
    """调用文本模型增强图片提示词"""
    from config import get_api_key, get_base_url, get_text_model

    model = get_text_model()
    api_key = get_api_key()
    base_url = get_base_url().rstrip("/")

    system_prompt = """你是一个专业的AI图片生成提示词增强助手。用户会输入一个简短的图片描述，你的任务是根据以下结构将它扩展为详细的图片生成提示词：

要求：
1. 保持用户的原始意图
2. 补充画面细节：主体特征、场景环境、视觉风格、光线氛围、构图角度、画质要求
3. 使用中文描述
4. 输出格式为一段完整的描述文字，约 2-4 句话
5. 只输出增强后的提示词，不要额外解释

示例：
用户输入："一只猫"
输出："一只威风凛凛的老虎坐在月光照耀的高山之巅，毛发在月光下泛着银光，背景是深邃的星空和绵延的山脉，电影级构图，超高清画质，史诗感的氛围。"

用户输入："风景照"
输出："一片被晨雾笼罩的宁静湖泊，湖面倒映着远处层峦叠嶂的雪山，岸边生长着金黄色的芦苇荡，第一缕晨光穿透云层洒在湖面上，治愈系风景摄影，4K超高清分辨率。"

现在，请增强以下提示词："""

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 512,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=True)) as session:
        async with session.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=aiohttp.ClientTimeout(total=30),
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"].strip()
            error_msg = await resp.text()
            logger.error("Enhance prompt failed: %d %s", resp.status, error_msg)
            raise Exception(f"增强提示词失败: {resp.status}")
