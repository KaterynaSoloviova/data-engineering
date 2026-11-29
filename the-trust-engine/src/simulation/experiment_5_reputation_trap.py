
import pandas as pd

from agent import Agent
from society import (
    spread_negative_information_cascade,
    run_society,
    calculate_simulation_metrics
)


def create_test_network():
    """Create a society with a fixed social network."""

    agents = [
        Agent(1, "C"),
        Agent(2, "C"),
        Agent(3, "C"),
        Agent(4, "C"),
        Agent(5, "C"),
    ]

    network = {
        1: [2, 3],
        2: [1, 4],
        3: [1, 4],
        4: [2, 3, 5],
        5: [4]
    }

    for agent in agents:
        agent.neighbors = network[agent.agent_id]

    return agents


experiment_results = []

n_simulations = 30

for simulation_id in range(n_simulations):

    for scenario in ["Control", "Reputation Trap"]:

        agents = create_test_network()

        # Apply the unfair rating only in the Reputation Trap scenario
        if scenario == "Reputation Trap":

            target = agents[0]

            target.receive_unfair_negative_rating(
                penalty=5
            )

            spread_negative_information_cascade(
                agents,
                target_agent_id=target.agent_id,
                penalty=2,
                max_levels=2
            )

        # Run the society simulation
        results = run_society(
            agents,
            rounds=10,
            reputation_influence=1.0
        )

        metrics = calculate_simulation_metrics(results)

        # Count how often Agent 1 was selected as a partner
        target_selections = sum(
            result["agent_1_id"] == 1
            or result["agent_2_id"] == 1
            for result in results
        )

        # Calculate average personal trust in Agent 1
        trust_values = [
            agent.trust_scores.get(1, 0)
            for agent in agents
            if agent.agent_id != 1
        ]

        average_trust = (
            sum(trust_values) / len(trust_values)
        )

        experiment_results.append({
            "simulation_id": simulation_id + 1,
            "scenario": scenario,
            "cooperation_rate": metrics["cooperation_rate"],
            "defection_rate": metrics["defection_rate"],
            "average_score": metrics["average_score"],
            "target_selections": target_selections,
            "average_trust_in_target": average_trust
        })


# Convert results to a DataFrame
results_df = pd.DataFrame(experiment_results)

# Calculate average results for each scenario
summary = results_df.groupby("scenario").agg(
    cooperation_mean=("cooperation_rate", "mean"),
    cooperation_std=("cooperation_rate", "std"),
    average_score_mean=("average_score", "mean"),
    target_selections_mean=("target_selections", "mean"),
    average_trust_mean=("average_trust_in_target", "mean")
).reset_index()

# Save detailed and summary results
results_df.to_csv(
    "data/simulation/experiment_5_all_runs.csv",
    index=False
)

summary.to_csv(
    "data/simulation/experiment_5_results.csv",
    index=False
)

print("\nTHE REPUTATION TRAP — 30 SIMULATIONS")
print("------------------------------------")
print(summary.round(3).to_string(index=False))

print("\nExperiment 5 completed!")
