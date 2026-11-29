
import pandas as pd

from society import (
    create_society,
    create_social_network,
    run_society,
    calculate_simulation_metrics
)

social_influence_levels = [0, 0.25, 0.5, 0.75, 1.0]
n_simulations = 30

experiment_results = []

for influence in social_influence_levels:

    for simulation in range(n_simulations):

        agents = create_society(
            total_agents=10,
            cooperation_rate=0.5
        )

        agents = create_social_network(
            agents,
            connections_per_agent=3
        )

        for agent in agents:
            agent.social_influence = influence

        results = run_society(
            agents,
            rounds=10,
            reputation_influence=0
        )

        metrics = calculate_simulation_metrics(results)

        experiment_results.append({
            "simulation": simulation + 1,
            "social_influence": influence,
            "cooperation_rate": metrics["cooperation_rate"],
            "defection_rate": metrics["defection_rate"],
            "average_score": metrics["average_score"]
        })

# Store results from all individual simulations
raw_df = pd.DataFrame(experiment_results)

raw_df.to_csv(
    "data/simulation/experiment_4_all_runs.csv",
    index=False
)

# Calculate average results for each influence level
summary_df = raw_df.groupby("social_influence").agg(
    cooperation_mean=("cooperation_rate", "mean"),
    cooperation_std=("cooperation_rate", "std"),
    defection_mean=("defection_rate", "mean"),
    average_score_mean=("average_score", "mean")
).reset_index()

print("\nTHE COLLECTIVE MIND — 30 SIMULATIONS")
print("-----------------------------------")
print(summary_df.round(2).to_string(index=False))

summary_df.to_csv(
    "data/simulation/experiment_4_results.csv",
    index=False
)

print("\nAll results saved successfully!")
