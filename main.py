from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import Base, engine, get_db
from schemas import SmartHomePlanCreate
from crud import create_plan, get_plans, get_plan

from datetime import datetime, timezone

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Home Plans API")


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def response_data(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": timestamp()
    }


@app.post("/smart-home-plans", status_code=201)
def add_plan(
        plan: SmartHomePlanCreate,
        request: Request,
        db: Session = Depends(get_db)
):
    try:
        new_plan = create_plan(db, plan)

        return response_data(
            201,
            "Thêm gói thiết bị thành công",
            None,
            {
                "id": new_plan.id,
                "plan_code": new_plan.plan_code,
                "plan_name": new_plan.plan_name,
                "device_quantity": new_plan.device_quantity,
                "price": new_plan.price
            },
            request.url.path
        )

    except IntegrityError:
        return JSONResponse(
            status_code=400,
            content=response_data(
                400,
                "Plan code already exists",
                "Bad Request",
                None,
                request.url.path
            )
        )


@app.get("/smart-home-plans")
def all_plans(
        request: Request,
        db: Session = Depends(get_db)
):
    plans = get_plans(db)

    data = []

    for plan in plans:
        data.append({
            "id": plan.id,
            "plan_code": plan.plan_code,
            "plan_name": plan.plan_name,
            "device_quantity": plan.device_quantity,
            "price": plan.price
        })

    return response_data(
        200,
        "Lấy danh sách thành công",
        None,
        data,
        request.url.path
    )


@app.get("/smart-home-plans/{plan_id}")
def one_plan(
        plan_id: int,
        request: Request,
        db: Session = Depends(get_db)
):
    plan = get_plan(db, plan_id)

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Plan not found"
        )

    return response_data(
        200,
        "Lấy chi tiết thành công",
        None,
        {
            "id": plan.id,
            "plan_code": plan.plan_code,
            "plan_name": plan.plan_name,
            "device_quantity": plan.device_quantity,
            "price": plan.price
        },
        request.url.path
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=response_data(
            exc.status_code,
            exc.detail,
            "Not Found",
            None,
            request.url.path
        )
    )