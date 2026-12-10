"""Runtime settings, read from environment variables (see .env.example)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _bool(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def _list(value: str | None) -> tuple[str, ...]:
    return tuple(v.strip().lower() for v in (value or "").split(",") if v.strip())


@dataclass(frozen=True)
class Settings:
    azure_endpoint: str = ""
    azure_api_key: str = field(default="", repr=False)
    azure_deployment: str = ""
    azure_api_version: str = "2024-10-21"
    n8n_allowed_hosts: tuple[str, ...] = ()
    n8n_allow_http: bool = False
    docupedia_base_url: str = ""
    docupedia_spaces: tuple[str, ...] = ()
    docupedia_token: str = field(default="", repr=False)
    skills_dir: Path = PROJECT_ROOT / "skills"
    templates_dir: Path = PROJECT_ROOT / "templates"

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ImportError:  # optional
            pass
        return cls(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            azure_api_key=os.getenv("AZURE_OPENAI_API_KEY", ""),
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", ""),
            azure_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
            n8n_allowed_hosts=_list(os.getenv("N8N_ALLOWED_HOSTS")),
            n8n_allow_http=_bool(os.getenv("N8N_ALLOW_HTTP")),
            docupedia_base_url=os.getenv("DOCUPEDIA_BASE_URL", ""),
            docupedia_spaces=tuple(s.strip() for s in os.getenv("DOCUPEDIA_SPACES", "").split(",") if s.strip()),
            docupedia_token=os.getenv("DOCUPEDIA_TOKEN", ""),
            skills_dir=Path(os.getenv("SKILLS_DIR", str(PROJECT_ROOT / "skills"))),
            templates_dir=Path(os.getenv("TEMPLATES_DIR", str(PROJECT_ROOT / "templates"))),
        )


@lru_cache(maxsize=1)
def tls_verify():
    """Use the operating system's certificate store (company CAs) instead of certifi's bundle.
    Certificate verification stays ON; it is never disabled."""
    try:
        import ssl

        import truststore

        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except ImportError:
        return True


def make_llm(settings: Settings):
    """Create the Azure OpenAI chat model. Hosts may pass any LangChain chat model instead."""
    from langchain_openai import AzureChatOpenAI

    missing = [
        name
        for name, value in {
            "AZURE_OPENAI_ENDPOINT": settings.azure_endpoint,
            "AZURE_OPENAI_API_KEY": settings.azure_api_key,
            "AZURE_OPENAI_DEPLOYMENT": settings.azure_deployment,
        }.items()
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing settings: {', '.join(missing)}")
    import httpx

    return AzureChatOpenAI(
        azure_endpoint=settings.azure_endpoint,
        api_key=settings.azure_api_key,
        azure_deployment=settings.azure_deployment,
        api_version=settings.azure_api_version,
        temperature=0,
        http_client=httpx.Client(verify=tls_verify()),
        http_async_client=httpx.AsyncClient(verify=tls_verify()),
    )
