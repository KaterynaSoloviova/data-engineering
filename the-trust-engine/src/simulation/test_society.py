
from society import (
    create_society,
    run_society,
    calculate_simulation_metrics
)

agents = create_society(
    total_agents=5,
    cooperation_rate=0.6
)

results = run_society(
    agents,
    rounds=10,
    reputation_influence=0
)

metrics = calculate_simulation_metrics(results)

print("\nCOOPERATION METRICS")
print("-------------------")
print("Cooperation rate:", round(metrics["cooperation_rate"] * 100, 2), "%")
print("Defection rate:", round(metrics["defection_rate"] * 100, 2), "%")
print("Average score:", round(metrics["average_score"], 2))

print("\nSIMULATION SUMMARY")
print("------------------")
print("Number of agents:", len(agents))
print("Number of pairs:", len(agents) * (len(agents) - 1) // 2)
print("Number of recorded rounds:", len(results))

print("\nFirst recorded result:")
print(results[0])
