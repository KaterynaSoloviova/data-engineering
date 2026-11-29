
import pandas as pd

from agent import Agent
from game import PrisonersDilemma


class PatternAgent(Agent):

    def __init__(self, agent_id, actions):
        super().__init__(agent_id, "PATTERN")
        self.actions = actions
        self.round_number = 0

    def make_decision(self, opponent_id):
        action = self.actions[
            self.round_number % len(self.actions)
        ]

        self.round_number += 1

        return action


memory_depths = [1, 3, 5]

experiment_results = []

print("\nEXPERIMENT 2: THE COST OF BETRAYAL")
print("----------------------------------")

for depth in memory_depths:

    tft_agent = Agent(
        agent_id=1,
        strategy="TFT",
        memory_depth=depth
    )

    opponent = PatternAgent(
        agent_id=2,
        actions=["C", "D", "C", "C", "C", "C"]
    )

    game = PrisonersDilemma()

    results = game.play_repeated_game(
        tft_agent,
        opponent,
        rounds=10,
        verbose=False
    )

    cooperation_rate = sum(
        result["agent_1_action"] == "C"
        for result in results
    ) / len(results)

    experiment_results.append({
        "memory_depth": depth,
        "cooperation_rate": cooperation_rate,
        "tft_score": tft_agent.score,
        "opponent_score": opponent.score,
        "tft_reputation": tft_agent.reputation
    })

    print(
        f"Memory depth: {depth} | "
        f"Cooperation: {cooperation_rate * 100:.2f}% | "
        f"TFT score: {tft_agent.score}"
    )

results_df = pd.DataFrame(experiment_results)

results_df.to_csv(
    "data/simulation/experiment_2_results.csv",
    index=False
)

print("\nExperiment 2 results saved successfully!")
