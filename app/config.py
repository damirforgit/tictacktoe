import os

try:
    # optional: load from .env if present
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()  # nosec
except Exception:
    pass


def get_host() -> str:
    return os.getenv('TTT_HOST', 'localhost')


def get_port() -> int:
    try:
        return int(os.getenv('TTT_PORT', '8080'))
    except ValueError:
        return 8080


