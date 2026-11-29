
from agent import Agent
from game import PrisonersDilemma

tft = Agent(1, "TFT")
opponent = Agent(2, "C")

game = PrisonersDilemma()

# Round 1: opponent cooperates
game.play_round(tft, opponent)

print("After cooperation:", tft.make_decision(2))

# Change opponent's strategy to defection
opponent.strategy = "D"

# Round 2: opponent defects
game.play_round(tft, opponent)

print("After betrayal:", tft.make_decision(2))

# Change opponent's strategy back to cooperation
opponent.strategy = "C"

# Round 3: opponent cooperates again
game.play_round(tft, opponent)

print("After renewed cooperation:", tft.make_decision(2))
