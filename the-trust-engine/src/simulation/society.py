
from agent import Agent
from game import PrisonersDilemma

def create_society(
    total_agents=10,
    cooperation_rate=0.7
):
    agents = []

    number_of_cooperators = round(
        total_agents * cooperation_rate
    )

    number_of_defectors = (
        total_agents - number_of_cooperators
    )

    agent_id = 1

    for _ in range(number_of_cooperators):
        agents.append(Agent(agent_id, "C"))
        agent_id += 1

    for _ in range(number_of_defectors):
        agents.append(Agent(agent_id, "D"))
        agent_id += 1

    return agents


def create_pairs(agents):
    pairs = []

    for i in range(len(agents)):
        for j in range(i + 1, len(agents)):
            pairs.append((agents[i], agents[j]))

    return pairs

def run_society(agents):
    game = PrisonersDilemma()
    pairs = create_pairs(agents)

    for agent_1, agent_2 in pairs:
        decision_1, decision_2, score_1, score_2 = game.play_round(
            agent_1,
            agent_2
        )

        print(
            f"Agent {agent_1.agent_id} vs Agent {agent_2.agent_id} | "
            f"Actions: {decision_1}, {decision_2} | "
            f"Scores: {score_1}, {score_2}"
        )
