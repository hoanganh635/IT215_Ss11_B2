from sqlalchemy.orm import Session
from models import SmartHomePlan


def create_plan(db: Session, plan):
    new_plan = SmartHomePlan(**plan.model_dump())

    try:
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        return new_plan

    except Exception:
        db.rollback()
        raise


def get_plans(db: Session):
    return db.query(SmartHomePlan).all()


def get_plan(db: Session, plan_id: int):
    return db.query(SmartHomePlan).filter(
        SmartHomePlan.id == plan_id
    ).first()