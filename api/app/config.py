from pydantic import SecretStr
from pydantic_settings import BaseSettings
from sqlalchemy import URL


class Settings(BaseSettings):
    """应用配置，从环境变量读取：postgres_user 对应 POSTGRES_USER，以此类推。

    没有默认值的是必填项，缺少时应用会直接启动失败，而不是运行到一半才报错。
    """

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str
    # SecretStr 打印出来是 **********，避免密码被意外写进日志
    postgres_password: SecretStr
    postgres_db: str

    @property
    def database_url(self) -> URL:
        # 用 URL.create 而不是拼接字符串，密码里有 @ / : 等特殊字符也不会出错
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )
