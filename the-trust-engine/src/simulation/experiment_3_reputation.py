
import pandas as pd

from society import (
    create_society,
    run_society,
    calculate_simulation_metrics
)

reputation_levels = [0, 0.1, 1]

experiment_results = []

print("\nEXPERIMENT 3: REPUTATION MATTERS")
print("--------------------------------")

for influence in reputation_levels:

    agents = create_society(
        total_agents=10,
        cooperation_rate=0.7
    )

    results = run_society(
        agents,
        rounds=10,
        reputation_influence=influence
    )

    metrics = calculate_simulation_metrics(results)

    experiment_results.append({
        "reputation_influence": influence,
        "cooperation_rate": metrics["cooperation_rate"],
        "defection_rate": metrics["defection_rate"],
        "average_score": metrics["average_score"]
    })

    print(
        f"Reputation influence: {influence} | "
        f"Cooperation: {metrics['cooperation_rate'] * 100:.2f}% | "
        f"Average score: {metrics['average_score']:.2f}"
    )

results_df = pd.DataFrame(experiment_results)

results_df.to_csv(
    "data/simulation/experiment_3_results.csv",
    index=False
)

print("\nExperiment 3 results saved successfully!")
