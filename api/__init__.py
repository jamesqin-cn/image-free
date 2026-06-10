from fastapi import APIRouter

router = APIRouter()

from .image import router as image_router  # noqa: E402
from .video import router as video_router  # noqa: E402

router.include_router(image_router, prefix="/image", tags=["image"])
router.include_router(video_router, prefix="/video", tags=["video"])
