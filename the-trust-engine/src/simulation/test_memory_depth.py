
from agent import Agent

# Create two agents with different memory depths
short_memory_agent = Agent(1, "TFT", memory_depth=1)
long_memory_agent = Agent(2, "TFT", memory_depth=3)

# Give both agents the same opponent history
history = ["C", "D", "C"]

short_memory_agent.memory[99] = history.copy()
long_memory_agent.memory[99] = history.copy()

# Ask both agents to make a decision
short_decision = short_memory_agent.make_decision(99)
long_decision = long_memory_agent.make_decision(99)

print("Opponent history:", history)
print("Short memory decision:", short_decision)
print("Long memory decision:", long_decision)
