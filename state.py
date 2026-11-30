
from typing import TypedDict, NotRequired, Any


# Planlama tarih aralığı
class PlanningPeriod(TypedDict):
    start_date: str
    end_date: str


# Planner tarafından oluşturulan görev
class PlanTask(TypedDict):
    task_id: str
    description: str
    required_data: list[str]


# Executor tarafından oluşturulan sipariş kalemi

class PurchaseOrderItem(TypedDict):
    item_id: str
    item_name: str
    quantity: int
    unit_price_kurus: int
    total_price_kurus: int

    supplier_id: NotRequired[str]
    supplier_name: NotRequired[str]
    unit: NotRequired[str]



# Executor sonuçları
class ExecutionResults(TypedDict):
    purchase_order: list[PurchaseOrderItem]
    total_cost_kurus: int
    remaining_budget_kurus: int
    unmet_needs: list[str]


# Evaluator değerlendirme sonucu
class EvaluationResult(TypedDict):
    approved: bool
    feedback: str
    issues: list[str]


# LangGraph ortak State yapısı
class HealthOrchestratorState(TypedDict):

    # Kullanıcı ve talep bilgileri
    user_request: str
    hospital_id: str
    budget_kurus: int
    planning_period: PlanningPeriod

    # Ajanların ürettiği veriler
    plan: NotRequired[list[PlanTask]]
    retrieved_context: NotRequired[list[dict[str, Any]]]
    execution_results: NotRequired[ExecutionResults]
    evaluation_result: NotRequired[EvaluationResult]

    # Hata ve yeniden deneme yönetimi
    errors: NotRequired[list[str]]
    retry_count: int
    max_retries: int

    # Nihai çıktı
    final_report: NotRequired[str]
