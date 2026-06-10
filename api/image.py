from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter

from models import ImageGenerateRequest, ApiResponse
from tasks.background_tasks import create_task, update_task
from services.factory import get_generator
from tasks.db import create_task as db_create

logger = logging.getLogger("api.image")

router = APIRouter()


@router.post("")
async def generate_image(req: ImageGenerateRequest):
    """创建图片生成任务"""
    task = create_task()
    tid = task["task_id"]
    update_task(tid, status="processing")
    await db_create(tid, req.prompt, req.aspect_ratio)

    asyncio.create_task(_do_generate(tid, req.prompt, req.aspect_ratio))

    return ApiResponse(code=0, message="任务已创建", data={
        "task_id": tid, "status": "pending"
    })


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """查询图片生成任务状态"""
    from tasks.background_tasks import get_task

    task = get_task(task_id)
    if not task:
        return ApiResponse(code=1, message="任务不存在", data={
            "task_id": task_id, "status": "failed", "error": "任务不存在"})

    return ApiResponse(code=0, message="ok", data={
        "task_id": task["task_id"],
        "status": task["status"],
        "image_url": task.get("image_url"),
        "error": task.get("error"),
    })


SIZE_MAP = {
    "1:1": "1024x1024",
    "3:4": "768x1024",
    "4:3": "1024x768",
    "9:16": "576x1024",
    "16:9": "1024x576",
}


async def _do_generate(task_id: str, prompt: str, aspect_ratio: str):
    """后台执行图片生成"""
    logger.info("Starting image generation for task %s", task_id)
    try:
        size = SIZE_MAP.get(aspect_ratio, "1024x1024")
        generator = get_generator()
        result = await generator.generate(prompt, size)

        if result.startswith("task:"):
            actual_task_id = result[5:]
            for _ in range(40):
                await asyncio.sleep(3)
                poll_result = await generator.poll(actual_task_id)
                poll_status = poll_result.get("status", "processing")

                if poll_status == "completed":
                    update_task(task_id, status="completed", image_url=poll_result.get("image_url"))
                    logger.info("Task %s completed", task_id)
                    return
                elif poll_status == "failed":
                    update_task(task_id, status="failed", error=poll_result.get("error"))
                    logger.error("Task %s failed: %s", task_id, poll_result.get("error"))
                    return
                else:
                    logger.debug("Task %s still processing...", task_id)

            update_task(task_id, status="failed", error="生成超时")
            logger.error("Task %s timed out", task_id)

        else:
            update_task(task_id, status="completed", image_url=result)
            logger.info("Task %s completed (sync)", task_id)

    except Exception as e:
        err_msg = str(e) or repr(e)
        logger.exception("Task %s failed: %s", task_id, err_msg)
        update_task(task_id, status="failed", error=err_msg)
