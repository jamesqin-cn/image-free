from __future__ import annotations

from fastapi import APIRouter
from models import ApiResponse

router = APIRouter()


@router.post("")
async def generate_video(req: dict):
    """TODO: 视频生成接口，预留"""
    return ApiResponse(code=0, message="视频生成功能开发中", data={"status": "coming_soon"})
