
from agent import Agent
from game import PrisonersDilemma

agent_1 = Agent(1, "C")
agent_2 = Agent(2, "D")

game = PrisonersDilemma()

game.play_round(agent_1, agent_2)

print("AGENT 1")
print("Own reputation:", agent_1.reputation)
print("Trust scores:", agent_1.trust_scores)
print("Memory:", agent_1.memory)

print("\nAGENT 2")
print("Own reputation:", agent_2.reputation)
print("Trust scores:", agent_2.trust_scores)
print("Memory:", agent_2.memory)

