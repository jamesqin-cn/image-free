import os
from pathlib import Path

from dotenv import load_dotenv

_ENV_PATH = Path(__file__).parent / ".env"


def load_config():
    """加载 .env 配置"""
    """加载 .env 配置"""
    if _ENV_PATH.exists():
        load_dotenv(_ENV_PATH, override=True)
    else:
        example = _ENV_PATH.parent / ".env.example"
        if example.exists():
            load_dotenv(example, override=True)
    # 设置 SSL cert 文件 (macOS Python 修复)
    import certifi
    os.environ["SSL_CERT_FILE"] = certifi.where()
    os.environ["CURL_CA_BUNDLE"] = certifi.where()


def is_configured() -> bool:
    """检查是否已完成配置"""
    if not _ENV_PATH.exists():
        return False
    from dotenv import dotenv_values
    values = dotenv_values(str(_ENV_PATH))
    return bool(values.get("LLM_API_KEY", "").strip())


def get_port() -> int:
    return int(os.getenv("APP_PORT", "8003"))


def get_base_url() -> str:
    return os.getenv("LLM_BASE_URL", "https://apihub.agnes-ai.com")


def get_api_key() -> str:
    from dotenv import dotenv_values
    values = dotenv_values(str(_ENV_PATH))
    return values.get("LLM_API_KEY", "").strip()


def get_text_model() -> str:
    return os.getenv("LLM_TEXT_MODEL", "agnes-2.0-flash")


def get_model() -> str:
    return os.getenv("LLM_IMAGE_MODEL", "agnes-image-2.1-flash")
