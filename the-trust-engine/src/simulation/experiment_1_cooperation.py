
from society import create_society, run_society, calculate_simulation_metrics
import pandas as pd

# Test different proportions of cooperative agents
cooperation_rates = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]

print("\nEXPERIMENT 1: CAN COOPERATION SURVIVE?")
print("--------------------------------------")

experiment_results = []

for rate in cooperation_rates:

    agents = create_society(
        total_agents=10,
        cooperation_rate=rate
    )

    results = run_society(
        agents,
        rounds=10
    )

    metrics = calculate_simulation_metrics(results)

    experiment_results.append({
        "initial_cooperation_rate": rate,
        "final_cooperation_rate": metrics["cooperation_rate"],
        "defection_rate": metrics["defection_rate"],
        "average_score": metrics["average_score"]
    })

    print(
        f"Initial cooperation: {rate * 100:.0f}% | "
        f"Final cooperation: {metrics['cooperation_rate'] * 100:.2f}% | "
        f"Defection: {metrics['defection_rate'] * 100:.2f}% | "
        f"Average score: {metrics['average_score']:.2f}"
    )

results_df = pd.DataFrame(experiment_results)

results_df.to_csv(
    "data/simulation/experiment_1_results.csv",
    index=False
)

print("\nExperiment results saved successfully!")    
