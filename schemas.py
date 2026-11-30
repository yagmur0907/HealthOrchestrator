
from pydantic import BaseModel, Field


# ---------------------------------
# PLANNER OUTPUT
# ---------------------------------

class PlanTaskSchema(BaseModel):
    task_id: str
    description: str
    required_data: list[str]


class PlannerOutput(BaseModel):
    plan: list[PlanTaskSchema]


# ---------------------------------
# EXECUTOR OUTPUT
# ---------------------------------

class PurchaseOrderItemSchema(BaseModel):
    item_id: str
    item_name: str
    quantity: int = Field(ge=0)
    unit_price_kurus: int = Field(ge=0)
    total_price_kurus: int = Field(ge=0)

    supplier_id: str | None = None
    supplier_name: str | None = None
    unit: str | None = None


class ExecutorOutput(BaseModel):
    purchase_order: list[PurchaseOrderItemSchema]
    total_cost_kurus: int = Field(ge=0)
    remaining_budget_kurus: int
    unmet_needs: list[str]


# ---------------------------------
# EVALUATOR OUTPUT
# ---------------------------------

class EvaluatorOutput(BaseModel):
    approved: bool
    feedback: str
    issues: list[str]
