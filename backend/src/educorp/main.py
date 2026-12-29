from fastapi import FastAPI

from educorp.api import health


def create_app() -> FastAPI:
    """App Factory: Cria e configura uma nova instância do FastAPI"""

    app = FastAPI(
        title="EduCorp AI Hub",
        version="0.1.0",
        description="Assitente de IA corporativo multi-modelo com RAG seguro (RBAC) e MCP.",
    )
    app.include_router(health.router)

    return app


app = create_app()
