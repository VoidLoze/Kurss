from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    gateway_host: str = "0.0.0.0"
    gateway_port: int = 8000

    jwt_secret: str = "course-project-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    users_service_url: str = "http://localhost:8001"
    products_service_url: str = "http://localhost:8002"

    token_bucket_capacity: int = 10
    token_bucket_refill_rate: float = 2.0

    sliding_window_size_seconds: int = 60
    sliding_window_max_requests: int = 30

    rate_limit_strategy: str = "token_bucket"


settings = Settings()
