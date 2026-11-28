from agent import Agent
from game import PrisonersDilemma

# Create two cooperative agents
agent_1 = Agent(1, "C")
agent_2 = Agent(2, "C")

# Create the game
game = PrisonersDilemma()

print("COOPERATOR VS COOPERATOR")
print("------------------------")

# Play 10 rounds
game.play_repeated_game(
    agent_1,
    agent_2,
    rounds=10
)

print("\nFINAL RESULTS")
print("Agent 1 score:", agent_1.score)
print("Agent 2 score:", agent_2.score)

print("Agent 1 reputation:", agent_1.reputation)
print("Agent 2 reputation:", agent_2.reputation)
