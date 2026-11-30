
from langgraph.graph import StateGraph, START, END

from state import HealthOrchestratorState
from schemas import (
    PlannerOutput,
    ExecutorOutput,
    EvaluatorOutput
)

# ---------------------------------
# 1. PLANNER NODE
# ---------------------------------

def planner_node(state: HealthOrchestratorState):

    print("\n[PLANNER] Görev planı hazırlanıyor...")

    plan = [
        {
            "task_id": "TASK_1",
            "description": "Hastanenin mevcut stoklarını incele",
            "required_data": ["inventory.csv"]
        },
        {
            "task_id": "TASK_2",
            "description": "Ürün tüketimlerini ve ihtiyaçları hesapla",
            "required_data": ["consumption.csv"]
        },
        {
            "task_id": "TASK_3",
            "description": "Bütçeye uygun sipariş planı oluştur",
            "required_data": ["suppliers.csv"]
        }
    ]

    return {"plan": plan}


# ---------------------------------
# 2. EXECUTOR NODE
# ---------------------------------

def executor_node(state: HealthOrchestratorState):

    print("\n[EXECUTOR] Sipariş planı hazırlanıyor...")

    # Geçici test sonucu.
    # Gerçek stok ve fiyat hesaplamaları daha sonra eklenecek.

    results = {
        "purchase_order": [],
        "total_cost_kurus": 0,
        "remaining_budget_kurus": state["budget_kurus"],
        "unmet_needs": []
    }

    return {"execution_results": results}


# ---------------------------------
# 3. EVALUATOR NODE
# ---------------------------------

def evaluator_node(state: HealthOrchestratorState):

    print("\n[EVALUATOR] Sipariş planı değerlendiriliyor...")

    results = state["execution_results"]

    issues = []

    if results["total_cost_kurus"] > state["budget_kurus"]:
        issues.append("Sipariş toplamı bütçeyi aşıyor.")

    if results["unmet_needs"]:
        issues.append("Karşılanmamış ihtiyaçlar bulunuyor.")

    approved = len(issues) == 0

    evaluation = {
        "approved": approved,
        "feedback": (
            "Sipariş planı onaylandı."
            if approved
            else "Sipariş planında düzeltme gerekiyor."
        ),
        "issues": issues
    }

    return {
        "evaluation_result": evaluation,
        "errors": issues
    }


# ---------------------------------
# 4. RETRY COUNTER NODE
# ---------------------------------

def increment_retry_node(state: HealthOrchestratorState):

    new_count = state["retry_count"] + 1

    print(f"\n[SYSTEM] Yeniden deneme: {new_count}")

    return {"retry_count": new_count}


# ---------------------------------
# 5. FINAL REPORT NODE
# ---------------------------------

def final_report_node(state: HealthOrchestratorState):

    evaluation = state["evaluation_result"]

    if evaluation["approved"]:
        report = (
            "Sipariş planı başarıyla onaylandı.\n"
            f"Toplam maliyet: "
            f"{state['execution_results']['total_cost_kurus']} kuruş"
        )
    else:
        report = (
            "Sipariş planı onaylanamadı.\n"
            "Maksimum yeniden deneme sayısına ulaşıldı.\n"
            f"Son değerlendirme: {evaluation['feedback']}"
        )

    print("\n[SYSTEM] Süreç tamamlandı.")

    return {"final_report": report}


# ---------------------------------
# 6. CONDITIONAL ROUTING
# ---------------------------------

def route_after_evaluation(state: HealthOrchestratorState):

    evaluation = state["evaluation_result"]

    if evaluation["approved"]:
        return "finalize"

    if state["retry_count"] < state["max_retries"]:
        return "retry"

    return "finalize"


# ---------------------------------
# 7. LANGGRAPH WORKFLOW
# ---------------------------------

# ---------------------------------
# AGENT OUTPUT VALIDATION
# ---------------------------------

def validate_planner_node(node):

    def wrapped(state):

        output = node(state)

        validated = PlannerOutput.model_validate({
            "plan": output["plan"]
        })

        return {
            "plan": [
                task.model_dump()
                for task in validated.plan
            ]
        }

    return wrapped


def validate_executor_node(node):

    def wrapped(state):

        output = node(state)

        validated = ExecutorOutput.model_validate(
            output["execution_results"]
        )

        return {
            "execution_results": validated.model_dump()
        }

    return wrapped


def validate_evaluator_node(node):

    def wrapped(state):

        output = node(state)

        validated = EvaluatorOutput.model_validate(
            output["evaluation_result"]
        )

        return {
            "evaluation_result": validated.model_dump(),
            "errors": output.get("errors", validated.issues)
        }

    return wrapped


def build_graph(
    planner=planner_node,
    executor=executor_node,
    evaluator=evaluator_node
):

    workflow = StateGraph(HealthOrchestratorState)

    # Ajanları ve sistem node'larını ekle
    workflow.add_node("planner", validate_planner_node(planner))
    workflow.add_node("executor", validate_executor_node(executor))
    workflow.add_node("evaluator", validate_evaluator_node(evaluator))
    workflow.add_node("increment_retry", increment_retry_node)
    workflow.add_node("finalize", final_report_node)

    # Başlangıç ve normal akış
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "executor")
    workflow.add_edge("executor", "evaluator")

    # Evaluator sonucuna göre yönlendirme
    workflow.add_conditional_edges(
        "evaluator",
        route_after_evaluation,
        {
            "retry": "increment_retry",
            "finalize": "finalize"
        }
    )

    # Yeniden deneme akışı
    workflow.add_edge("increment_retry", "planner")

    # Sürecin sonlandırılması
    workflow.add_edge("finalize", END)

    return workflow.compile()

