from fastapi import FastAPI

from app.api.auth import router as auth_router


app = FastAPI(title='Task Manager API',  description='API for managing tasks, users and comments', version='0.1.3')


app.include_router(auth_router)


@app.get('/health', tags=['Health'])
def health_check() -> dict[str, str]:
    return {'status': 'ok'}
