"""异步任务持久化 — SQLite 存储"""

from __future__ import annotations

import aiosqlite
import asyncio
from pathlib import Path
from typing import Optional, List
from contextlib import asynccontextmanager

DB_PATH = Path(__file__).parent.parent / "data" / "tasks.sqlite"


async def _init_db():
    """初始化数据库表"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'pending',
                image_url TEXT DEFAULT NULL,
                error TEXT DEFAULT NULL,
                prompt TEXT DEFAULT NULL,
                aspect_ratio TEXT DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


def get_task(task_id: str) -> Optional[dict]:
    """同步获取任务 — 供 API 查询使用"""
    import sqlite3
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT task_id, status, image_url, error, prompt, aspect_ratio, created_at, updated_at FROM tasks WHERE task_id = ?",
            (task_id,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    except Exception:
        return None


async def update_task(task_id: str, **kwargs) -> None:
    """异步更新任务"""
    if not kwargs:
        return
    kwargs["updated_at"] = "CURRENT_TIMESTAMP"
    set_clause = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [task_id]
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            f"UPDATE tasks SET {set_clause} WHERE task_id = ?", values
        )
        await db.commit()


async def create_task(task_id: str, prompt: str = "", aspect_ratio: str = "") -> None:
    """异步创建任务"""
    now = "CURRENT_TIMESTAMP"
    async with aiosqlite.connect(str(DB_PATH)) as db:
        await db.execute(
            "INSERT OR REPLACE INTO tasks (task_id, status, prompt, aspect_ratio, created_at, updated_at) "
            "VALUES (?, 'pending', ?, ?, ?, ?)",
            (task_id, prompt, aspect_ratio, now, now)
        )
        await db.commit()
