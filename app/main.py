from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.tasks import router as tasks_router
from app.api.users import router as users_router
from app.api.comments import router as comments_router


app = FastAPI(title='Task Manager API',  description='API for managing tasks, users and comments', version='0.2.0')


app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(users_router)
app.include_router(comments_router)


@app.get('/health', tags=['Health'])
def health_check() -> dict[str, str]:
    return {'status': 'ok'}
