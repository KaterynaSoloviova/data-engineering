
from agent import Agent
from society import select_partner
from collections import Counter

# Create three cooperative agents
agents = [
    Agent(1, "C"),
    Agent(2, "C"),
    Agent(3, "C")
]

selector = agents[0]
target = agents[1]
other = agents[2]

# Give all agents the same initial reputation
for agent in agents:
    agent.reputation = 0

def count_selections():
    selections = Counter()

    for _ in range(1000):
        partner = select_partner(
            selector,
            agents,
            reputation_influence=1.0
        )
        selections[partner.agent_id] += 1

    return selections

# Measure partner selection before the unfair rating
before = count_selections()

# Apply an unfair negative rating to agent 2
target.receive_unfair_negative_rating(penalty=5)

# Measure partner selection after the unfair rating
after = count_selections()

print("Selections BEFORE unfair rating:")
print(before)

print("\nSelections AFTER unfair rating:")
print(after)
