from fastapi import FastAPI, APIRouter
from fastapi.responses import JSONResponse
import uvicorn
import secrets

code_route = APIRouter()

@code_route.get("/")
def get_checkin_code(id: str):
    """
    内网打卡码服务 - 只有内网机器才能访问
    返回一个6位数的打卡码
    """
    # 生成一个6位数的打卡码
    checkin_code = secrets.randbelow(900000) + 100000
    return JSONResponse({
        "id": id,
        "checkin_code": str(checkin_code),
        "message": "打卡码获取成功（此服务仅内网可访问）"
    })

code_app = FastAPI(title="ssrf_demo_code", description="ssrf demo code - 内网打卡服务")

code_app.include_router(code_route)

if __name__ == "__main__":
    uvicorn.run(code_app, host="127.0.0.1", port=6127)