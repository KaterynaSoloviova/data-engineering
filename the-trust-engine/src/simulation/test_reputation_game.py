from agent import Agent
from game import PrisonersDilemma

agent_1 = Agent(1, "C")
agent_2 = Agent(2, "D")

game = PrisonersDilemma()

for round_number in range(3):
    game.play_round(agent_1, agent_2)

print("Agent 1 reputation:", agent_1.reputation)
print("Agent 2 reputation:", agent_2.reputation)
