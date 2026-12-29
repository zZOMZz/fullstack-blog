from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import Settings
from app.health import router as health_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """创建应用。测试时可以传入自己的配置，正常运行时从环境变量读取。"""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        # yield 之前在启动时执行，之后在关闭时执行
        # 不直接写 Settings()：类型检查器不知道必填项来自环境变量，会误报缺少参数
        config = settings or Settings.model_validate({})
        # engine 管理一组可复用的数据库连接（连接池），整个应用共用一个。
        # 这里还不会真正连接数据库，第一次查询时才会
        app.state.engine = create_async_engine(
            config.database_url,
            pool_pre_ping=True,  # 取出连接时先确认它还可用，数据库重启后能自动恢复
            connect_args={"connect_timeout": 3},  # 连不上时最多等 3 秒
        )
        yield
        await app.state.engine.dispose()

    app = FastAPI(
        title="Blog API",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    # 所有接口统一以 /api 开头，以后 nginx 靠这个前缀区分前端和后端
    app.include_router(health_router, prefix="/api")
    return app


app = create_app()
