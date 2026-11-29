
from agent import Agent

neighbors_actions = ["C", "C", "C", "D", "C"]

# Agent ignores social influence
independent_agent = Agent(
    agent_id=1,
    strategy="D",
    social_influence=0
)

# Agent always follows the neighborhood majority
social_agent = Agent(
    agent_id=2,
    strategy="D",
    social_influence=1
)

decision_independent = independent_agent.make_decision(
    opponent_id=99,
    neighbors_actions=neighbors_actions
)

decision_social = social_agent.make_decision(
    opponent_id=99,
    neighbors_actions=neighbors_actions
)

print("Neighbors' actions:", neighbors_actions)
print("Independent agent decision:", decision_independent)
print("Social agent decision:", decision_social)
