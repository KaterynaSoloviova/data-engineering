
from society import (
    create_society,
    run_society,
    calculate_simulation_metrics
)


# Create a small society with 5 agents
agents = create_society(
    total_agents=5,
    cooperation_rate=0.6
)

# Run the simulation and send events to Kafka
results = run_society(
    agents,
    rounds=3,
    reputation_influence=0,
    stream_to_kafka=True
)

# Calculate simulation metrics
metrics = calculate_simulation_metrics(results)

print("\nKAFKA STREAMING TEST")
print("--------------------")
print("Recorded rounds:", len(results))
print("Cooperation rate:", round(metrics["cooperation_rate"] * 100, 2), "%")
print("Average score:", metrics["average_score"])

print("\nEvents successfully sent to Kafka!")
