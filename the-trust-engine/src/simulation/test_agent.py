
from agent import Agent
from game import PrisonersDilemma

agent_1 = Agent(
    agent_id=1,
    strategy="C"
)

agent_2 = Agent(
    agent_id=2,
    strategy="D"
)

print("Agent 1:", agent_1.agent_id)
print(
    "Agent 1 strategy:",
    agent_1.make_decision(agent_2.agent_id)
)

print("Agent 2:", agent_2.agent_id)
print(
    "Agent 2 strategy:",
    agent_2.make_decision(agent_1.agent_id)
)

agent_1.score += 5

print("Agent 1 score:", agent_1.score)
print("Agent 2 score:", agent_2.score)



# Create a game
game = PrisonersDilemma()

# Play one round
result = game.play_round(agent_1, agent_2)

print("\nGAME RESULT")
print("Agent decisions:", result[0], result[1])
print("Points this round:", result[2], result[3])
print("Agent 1 total score:", agent_1.score)
print("Agent 2 total score:", agent_2.score)


scenarios = [
    ("C", "C"),
    ("C", "D"),
    ("D", "C"),
    ("D", "D")
]

for strategy_1, strategy_2 in scenarios:

    agent_1 = Agent(1, strategy_1)
    agent_2 = Agent(2, strategy_2)

    result = game.play_round(agent_1, agent_2)

    print(
        f"Agent 1: {strategy_1}, "
        f"Agent 2: {strategy_2} | "
        f"Points: {result[2]}, {result[3]}"
    )


agent_1.remember(agent_2.agent_id, "C")
agent_1.remember(agent_2.agent_id, "D")
agent_1.remember(agent_2.agent_id, "D")

print("\nAGENT MEMORY")
print("Agent 1 memory:", agent_1.memory)
print("Agent 2 memory:", agent_2.memory)

agent_1.update_reputation("C")
agent_1.update_reputation("C")
agent_1.update_reputation("D")

print("\nAGENT REPUTATION")
print("Agent 1 reputation:", agent_1.reputation)
print("Agent 2 reputation:", agent_2.reputation)