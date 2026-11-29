
from collections import Counter

from agent import Agent
from society import select_partner

# Create three agents
agent_1 = Agent(1, "C")
agent_2 = Agent(2, "C")
agent_3 = Agent(3, "C")

# Assign different reputation values
agent_1.reputation = 5
agent_2.reputation = 2
agent_3.reputation = -3

agents = [agent_1, agent_2, agent_3]

# Agent 3 selects a partner 1000 times
selections = []

for _ in range(1000):
    partner = select_partner(
        agent_3,
        agents,
        reputation_influence=0.1
    )
    selections.append(partner.agent_id)

# Count how often each partner was selected
selection_counts = Counter(selections)

print("\nPARTNER SELECTION RESULTS")
print("-------------------------")

for agent_id, count in sorted(selection_counts.items()):
    percentage = count / 1000 * 100

    print(
        f"Agent {agent_id}: "
        f"{count} selections ({percentage:.2f}%)"
    )
