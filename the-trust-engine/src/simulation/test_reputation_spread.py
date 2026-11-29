
from agent import Agent
from society import spread_negative_information

# Create four agents
agent_a = Agent(1, "C")
agent_b = Agent(2, "C")
agent_c = Agent(3, "C")
agent_d = Agent(4, "C")

agents = [agent_a, agent_b, agent_c, agent_d]

# Define the social network
agent_a.neighbors = [2, 3]
agent_b.neighbors = [1, 4]
agent_c.neighbors = [1, 4]
agent_d.neighbors = [2, 3]

# Apply an unfair negative rating to Agent A
agent_a.receive_unfair_negative_rating(penalty=5)

# Spread negative information about Agent A
informed_agents = spread_negative_information(
    agents,
    target_agent_id=1,
    penalty=2
)

print("Agent A reputation:", agent_a.reputation)
print("Agents informed about A:", informed_agents)

print("\nTrust in Agent A:")
print("Agent B:", agent_b.trust_scores.get(1, 0))
print("Agent C:", agent_c.trust_scores.get(1, 0))
print("Agent D:", agent_d.trust_scores.get(1, 0))

# Verify the results
assert set(informed_agents) == {2, 3}
assert agent_b.trust_scores[1] == -2
assert agent_c.trust_scores[1] == -2
assert agent_d.trust_scores.get(1, 0) == 0

print("\nReputation spread test passed!")
