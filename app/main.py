from fastapi import FastAPI


app = FastAPI(title='Task Manager API',  description='API for managing tasks, users and comments', version='0.1.1')


@app.get('/health', tags=['Health'])
def health_check() -> dict[str, str]:
    return {'status': 'ok'}
