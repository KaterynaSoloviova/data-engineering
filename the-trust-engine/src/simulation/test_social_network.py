
from society import create_society, create_social_network

# Create a society of 5 agents
agents = create_society(total_agents=5)

# Create social connections
agents = create_social_network(
    agents,
    connections_per_agent=3
)

print("\nSOCIAL NETWORK")
print("--------------")

for agent in agents:
    print(
        f"Agent {agent.agent_id} "
        f"neighbors: {agent.neighbors}"
    )

# Validate the network
for agent in agents:
    assert len(agent.neighbors) == 3
    assert agent.agent_id not in agent.neighbors

print("\nAll social network checks passed!")
