from society import create_society, run_society

agents = create_society()

print("SOCIETY SIMULATION")
print("------------------")

run_society(agents)

print("\nFINAL RESULTS")
for agent in agents:
    print(
        f"Agent {agent.agent_id}: "
        f"Score = {agent.score}, "
        f"Reputation = {agent.reputation}"
    )

print("\nTRUST SCORES")

for agent in agents:
    print(f"\nAgent {agent.agent_id}")

    for other_agent_id, trust in agent.trust_scores.items():
        print(f"  Trust in Agent {other_agent_id}: {trust}")    