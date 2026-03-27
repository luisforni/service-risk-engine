from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://finagents:changeme@postgres:5432/finagents"
    TRANSACTIONS_SERVICE_URL: str = "http://service-transactions:8002"
    RISK_HIGH_THRESHOLD: float = 0.7
    RISK_MEDIUM_THRESHOLD: float = 0.4

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
