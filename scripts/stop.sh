#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

echo "Stopping server on port ${APP_PORT:-8003}..."

# 用 fuser 杀掉占用端口的所有进程（包括 reload 的子进程）
PIDS=$(lsof -ti :${APP_PORT:-8003} 2>/dev/null || true)
if [ -z "$PIDS" ]; then
  echo "Nothing running on port ${APP_PORT:-8003}."
  rm -f .venv/server.pid
  exit 0
fi

# 先尝试 graceful shutdown
echo "Sending SIGTERM to PIDs: $PIDS"
echo "$PIDS" | xargs kill 2>/dev/null || true

# 等待进程完全退出
echo -n " Waiting..."
for i in $(seq 1 30); do
  if ! lsof -ti :${APP_PORT:-8003} >/dev/null 2>&1; then
    echo " Stopped."
    rm -f .venv/server.pid
    exit 0
  fi
  sleep 0.2
done

# 强制终止
echo " Force killing..."
echo "$PIDS" | xargs kill -9 2>/dev/null || true
sleep 0.5
rm -f .venv/server.pid
echo "Stopped."
