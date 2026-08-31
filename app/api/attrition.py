"""
app/api/attrition.py
POST /predict/attrition endpoint.
"""
from fastapi import APIRouter, HTTPException
from app.validation.employee_schema import EmployeeInput, PredictionResponse
from app.services.attrition_service import predict_and_log
from app.utils.logger import logger

router = APIRouter(prefix="/predict", tags=["Attrition Prediction"])


@router.post("/attrition", response_model=PredictionResponse, status_code=200)
async def predict_attrition_endpoint(employee: EmployeeInput):
    """
    Run attrition prediction for a single employee.

    - **Input**: Full employee record (validated by Pydantic — HTTP 400 on bad data)
    - **Returns**: probability (0–1), risk level (Low/Medium/High), model version
    - **Side effect**: Prediction is logged to data/predictions/ for drift monitoring
    """
    try:
        emp_dict    = employee.model_dump()
        employee_id = emp_dict.pop("EmployeeNumber", None)
        result      = predict_and_log(emp_dict, employee_id=employee_id)
        return PredictionResponse(**result)
    except Exception as exc:
        logger.error(f"Prediction error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
