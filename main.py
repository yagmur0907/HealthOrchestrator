
from graph import build_graph


def main():

    app = build_graph()

    initial_state = {
        "user_request": (
            "İstanbul'daki HOSPITAL_001 hastanesinin "
            "gelecek ayki tıbbi sarf malzeme ihtiyaçlarını "
            "belirle ve 100.000 TL bütçeye uygun sipariş "
            "planı oluştur."
        ),

        "hospital_id": "HOSPITAL_001",

        # 100.000 TL = 10.000.000 kuruş
        "budget_kurus": 10_000_000,

        "planning_period": {
            "start_date": "2026-12-01",
            "end_date": "2026-12-31"
        },

        "retry_count": 0,
        "max_retries": 3
    }

    print("HealthOrchestrator başlatılıyor...")

    result = app.invoke(initial_state)

    print("\n========== SONUÇ ==========")
    print(result["final_report"])


if __name__ == "__main__":
    main()
