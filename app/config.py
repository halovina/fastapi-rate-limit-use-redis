from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # MySQL Database Configuration
    DATABASE_HOSTNAME: str = "localhost"
    DATABASE_PORT: str = "3306"
    DATABASE_PASSWORD: str = "admin"
    DATABASE_NAME: str = "topup_db"
    DATABASE_USERNAME: str = "admin"
    
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    @property
    def database_url(self) -> str:
        return f"mysql+pymysql://{self.DATABASE_USERNAME}:{self.DATABASE_PASSWORD}@{self.DATABASE_HOSTNAME}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"

settings = Settings()