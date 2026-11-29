
from agent import Agent
from society import select_partner
from collections import Counter

# Create three agents
selector = Agent(1, "C")
target = Agent(2, "C")
other = Agent(3, "C")

agents = [selector, target, other]

# Give both potential partners equal global reputation
target.reputation = 0
other.reputation = 0

# Scenario 1: No personal distrust
before = Counter()

for _ in range(1000):
    partner = select_partner(
        selector,
        agents,
        reputation_influence=1.0
    )
    before[partner.agent_id] += 1

# Scenario 2: Selector distrusts Agent 2
selector.trust_scores[target.agent_id] = -5

after = Counter()

for _ in range(1000):
    partner = select_partner(
        selector,
        agents,
        reputation_influence=1.0
    )
    after[partner.agent_id] += 1

print("BEFORE personal distrust:")
print(before)

print("\nAFTER personal distrust:")
print(after)

assert after[target.agent_id] < before[target.agent_id]

print("\nPersonal trust selection test passed!")
