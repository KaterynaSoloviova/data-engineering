
from society import create_society

scenarios = [
    (10, 0.9),
    (10, 0.5),
    (100, 0.7),
    (100, 0.1)
]

for total_agents, cooperation_rate in scenarios:

    agents = create_society(
        total_agents=total_agents,
        cooperation_rate=cooperation_rate
    )

    cooperators = sum(
        1 for agent in agents
        if agent.strategy == "C"
    )

    defectors = sum(
        1 for agent in agents
        if agent.strategy == "D"
    )

    print(
        f"Total: {total_agents} | "
        f"C: {cooperators} | "
        f"D: {defectors}"
    )
