# from fastapi import FastAPI
# from app.database import get_connection

# app = FastAPI()


# @app.get("/")
# def test_db_connection():
#     try:
#         conn = get_connection()
#         conn.close()
#         return {"message": "Database connected successfully!"}
#     except Exception as e:
#         return {"error": str(e)}

from fastapi import FastAPI
from app.routes import router
from fastapi.responses import JSONResponse
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException


app = FastAPI()

# Handle HTTPExceptions globally
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail
        },
    )


# Handle validation errors globally
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": "Validation Error",
            "details": str(exc)
        },
    )



app.include_router(router)
