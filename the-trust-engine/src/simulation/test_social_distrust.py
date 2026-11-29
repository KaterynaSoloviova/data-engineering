
from agent import Agent

# Create three agents
agent_a = Agent(1, "C")
agent_b = Agent(2, "C")
agent_c = Agent(3, "C")

# Agent A receives an unfair negative rating
agent_a.receive_unfair_negative_rating(penalty=5)

print("Agent A reputation:", agent_a.reputation)

# Agent B and C receive negative information about A
agent_b.update_trust_from_social_information(
    other_agent_id=agent_a.agent_id,
    negative_signal=True
)

agent_c.update_trust_from_social_information(
    other_agent_id=agent_a.agent_id,
    negative_signal=True
)

print("\nAgent B trust in A:", agent_b.trust_scores[1])
print("Agent C trust in A:", agent_c.trust_scores[1])

# Verify the results
assert agent_a.reputation == -5
assert agent_b.trust_scores[1] == -2
assert agent_c.trust_scores[1] == -2

print("\nSocial distrust test passed!")
