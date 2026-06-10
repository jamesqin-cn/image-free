"""异步任务管理 — 保留内存+持久化两层"""

from __future__ import annotations

import uuid
from typing import Optional

from tasks.db import create_task as db_create, update_task as db_update

_task_cache: dict[str, dict] = {}


def create_task() -> dict:
    """创建新任务，返回任务信息"""
    task_id = uuid.uuid4().hex[:12]
    task = {"task_id": task_id, "status": "pending"}
    _task_cache[task_id] = task
    return task


def get_task(task_id: str) -> Optional[dict]:
    """获取任务：优先内存，回退到数据库"""
    if task_id in _task_cache:
        return _task_cache[task_id]
    # 回退到 DB 读取
    from tasks.db import get_task as db_get
    return db_get(task_id)


def update_task(task_id: str, **kwargs) -> None:
    """更新任务：同时更新内存和数据库"""
    if task_id in _task_cache:
        _task_cache[task_id].update(kwargs)
    else:
        # 如果不在内存中，从DB读取后更新
        from tasks.db import get_task as db_get
        t = db_get(task_id)
        if t:
            t.update(kwargs)
            _task_cache[task_id] = t
    # 同时写数据库
    db_update(task_id, **kwargs)
