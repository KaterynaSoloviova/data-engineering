from agent import Agent
from game import PrisonersDilemma

tft = Agent(1, "TFT")
cooperator = Agent(2, "C")
defector = Agent(3, "D")

game = PrisonersDilemma()

# First interaction with the cooperator
game.play_round(tft, cooperator)

# Interaction with the defector
game.play_round(tft, defector)

# Meet the cooperator again
decision = tft.make_decision(cooperator.agent_id)

print("TFT memory:", tft.memory)
print("Decision against cooperator:", decision)

# Meet the defector again
decision = tft.make_decision(defector.agent_id)

print("Decision against defector:", decision)