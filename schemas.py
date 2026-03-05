from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://adhc:adhc@db:5432/adhc"
    redis_url: str = "redis://redis:6379/0"
    rq_queue: str = "adhc"
    log_level: str = "INFO"

    llm_provider: str = "simulation"  # simulation | openai
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
