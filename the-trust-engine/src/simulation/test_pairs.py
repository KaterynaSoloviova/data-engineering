from society import create_society, create_pairs


agents = create_society()
pairs = create_pairs(agents)

print("AGENT PAIRS")
print("Total pairs:", len(pairs))

for agent_1, agent_2 in pairs:
    print(f"Agent {agent_1.agent_id} - Agent {agent_2.agent_id}")