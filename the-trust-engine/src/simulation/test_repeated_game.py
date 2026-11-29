from agent import Agent
from game import PrisonersDilemma

# Create two agents
tft = Agent(1, "TFT")
defector = Agent(2, "D")

# Create the game
game = PrisonersDilemma()

print("REPEATED PRISONER'S DILEMMA")
print("---------------------------")

# Play 10 rounds
results = game.play_repeated_game(
    tft,
    defector,
    rounds=10
)

print("\nFINAL RESULTS")
print("TFT score:", tft.score)
print("Defector score:", defector.score)

print("TFT reputation:", tft.reputation)
print("Defector reputation:", defector.reputation)

print("TFT memory:", tft.memory)

print("TFT last action:", tft.last_action)
print("Defector last action:", defector.last_action)