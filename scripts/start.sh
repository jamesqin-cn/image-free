#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

# 激活虚拟环境
if [ ! -d ".venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi
source .venv/bin/activate

# 安装依赖
if [ ! -f ".venv/.installed" ]; then
  echo "Installing dependencies..."
  pip install -r requirements.txt
  touch .venv/.installed
fi

# 确保旧进程已停止
if lsof -ti :${APP_PORT:-8003} >/dev/null 2>&1; then
  echo "Port ${APP_PORT:-8003} is already in use, stopping old server first..."
  bash "$(dirname "$0")/stop.sh" 2>/dev/null
  sleep 1
fi

# 启动服务（前台运行）
echo "Starting server on port ${APP_PORT:-8003}..."
uvicorn main:app --host 0.0.0.0 --port "${APP_PORT:-8003}" --reload --workers 2 \
  --reload-exclude 'scripts' \
  --reload-exclude 'data' \
  --reload-exclude 'logs' \
  --reload-exclude '__pycache__' \
  --reload-exclude '*.pyc' \
  --reload-include 'api/*.py' --reload-include 'services/*.py' --reload-include 'tasks/*.py' \
  --reload-include 'static/**/*.html' --reload-include 'static/**/*.css' --reload-include 'static/**/*.js' \
  --reload-include 'main.py' --reload-include 'config.py' --reload-include 'models.py' --reload-include 'log_config.py'
