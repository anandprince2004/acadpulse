from fastapi import APIRouter, Request

from database import (
    get_classification_rules,
    update_classification_rules
)

from schemas import ClassificationRules

router = APIRouter(
    prefix="/api/rules",
    tags=["Classification Rules"]
)

@router.get("")
def retrieve_rules(request: Request):
    return get_classification_rules(
        request.app.state.db_path
    )

@router.put("")
def modify_rules(rules: ClassificationRules, request: Request):
    db_path = request.app.state.db_path

    update_classification_rules(
        rules.model_dump(),
        db_path
    )

    return get_classification_rules(db_path)
