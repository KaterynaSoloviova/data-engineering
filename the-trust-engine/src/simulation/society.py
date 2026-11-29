
from agent import Agent
from game import PrisonersDilemma
import random
from datetime import datetime, timezone
import time

import sys
from pathlib import Path

STREAMING_PATH = (
    Path(__file__).resolve().parents[1] / "streaming"
)

sys.path.insert(0, str(STREAMING_PATH))

from producer import (
    create_producer,
    send_interaction_event,
    close_producer
)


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

def create_social_network(agents, connections_per_agent=3):

    for agent in agents:

        # All agents except the current agent
        possible_neighbors = [
            other for other in agents
            if other.agent_id != agent.agent_id
        ]

        # Select random neighbors
        number_of_connections = min(
            connections_per_agent,
            len(possible_neighbors)
        )

        selected_neighbors = random.sample(
            possible_neighbors,
            number_of_connections
        )

        # Store only neighbor IDs
        agent.neighbors = [
            neighbor.agent_id
            for neighbor in selected_neighbors
        ]

    return agents


def spread_negative_information(agents, target_agent_id, penalty=2):
    """
    Spread a negative reputation signal to the target's neighbors.
    """
    agents_by_id = {
        agent.agent_id: agent
        for agent in agents
    }

    informed_agents = []

    for agent in agents:
        if target_agent_id in agent.neighbors:
            agent.update_trust_from_social_information(
                other_agent_id=target_agent_id,
                negative_signal=True,
                penalty=penalty
            )
            informed_agents.append(agent.agent_id)

    return informed_agents


def spread_negative_information_cascade(
    agents,
    target_agent_id,
    penalty=2,
    max_levels=2
):
    """
    Spread negative information through multiple network levels.
    Each agent receives the signal only once.
    """
    informed = {target_agent_id}
    current_level = {target_agent_id}

    for _ in range(max_levels):
        next_level = set()

        for source_id in current_level:
            source_agent = next(
                agent for agent in agents
                if agent.agent_id == source_id
            )

            for neighbor_id in source_agent.neighbors:
                if neighbor_id in informed or neighbor_id in next_level:
                    continue
                neighbor = next(
                    agent for agent in agents
                    if agent.agent_id == neighbor_id
                )

                neighbor.update_trust_from_social_information(
                    other_agent_id=target_agent_id,
                    negative_signal=True,
                    penalty=penalty
                )

                next_level.add(neighbor_id)

        informed.update(next_level)
        current_level = next_level

        if not current_level:
            break

    return sorted(informed - {target_agent_id})


def create_pairs(agents):
    pairs = []

    for i in range(len(agents)):
        for j in range(i + 1, len(agents)):
            pairs.append((agents[i], agents[j]))

    return pairs



def select_partner(agent, agents, reputation_influence=1.0):

    candidates = [
        other for other in agents
        if other.agent_id != agent.agent_id
    ]

    if not candidates:
        return None

    if reputation_influence == 0:
        return random.choice(candidates)

    weights = []

    for other in candidates:

        # Global reputation
        reputation_weight = (
            1 + reputation_influence * other.reputation
        )

        # Personal trust
        personal_trust = agent.trust_scores.get(
            other.agent_id,
            0
        )

        trust_weight = 1 + reputation_influence * personal_trust

        # Combine both signals
        combined_weight = (
            reputation_weight + trust_weight
        ) / 2

        weights.append(max(0.1, combined_weight))

    return random.choices(
        candidates,
        weights=weights,
        k=1
    )[0]


def run_society(
    agents,
    rounds=10,
    reputation_influence=0,
    stream_to_kafka=False
):
    game = PrisonersDilemma()
    results = []

    producer = None

    if stream_to_kafka:
        producer = create_producer()

    agents_by_id = {
        agent.agent_id: agent
        for agent in agents
    }

    for agent_1 in agents:

        agent_2 = select_partner(
            agent_1,
            agents,
            reputation_influence=reputation_influence
        )

        if agent_2 is None:
            continue

        neighbors_actions_1 = [
            agents_by_id[neighbor_id].last_action
            for neighbor_id in agent_1.neighbors
            if agents_by_id[neighbor_id].last_action is not None
        ]

        neighbors_actions_2 = [
            agents_by_id[neighbor_id].last_action
            for neighbor_id in agent_2.neighbors
            if agents_by_id[neighbor_id].last_action is not None
        ]

        pair_results = game.play_repeated_game(
            agent_1,
            agent_2,
            rounds=rounds,
            verbose=False,
            neighbors_actions_1=neighbors_actions_1,
            neighbors_actions_2=neighbors_actions_2
        )

        # Process every round of this interaction
        for result in pair_results:

            event = {
                "event_timestamp": datetime.now(timezone.utc).isoformat(),
                "agent_1_id": agent_1.agent_id,
                "agent_2_id": agent_2.agent_id,
                **result
            }

            results.append(event)

            if producer is not None:
                send_interaction_event(producer, event)

    # Close Kafka connection after all agents finish
    if producer is not None:
        close_producer(producer)

    return results



def run_continuous_society(
    agents,
    duration_seconds=60,
    reputation_influence=0,
    stream_to_kafka=True,
    interval_seconds=0.5
):
    """
    Run continuous agent interactions for a specified duration.
    Each interaction generates an event that can be sent to Kafka.
    """

    if len(agents) < 2:
        raise ValueError("At least two agents are required.")

    game = PrisonersDilemma()
    results = []
    event_number = 0

    producer = None

    if stream_to_kafka:
        producer = create_producer()

    agents_by_id = {
        agent.agent_id: agent
        for agent in agents
    }

    start_time = time.monotonic()

    try:
        while time.monotonic() - start_time < duration_seconds:

            agent_1 = random.choice(agents)

            agent_2 = select_partner(
                agent_1,
                agents,
                reputation_influence=reputation_influence
            )

            if agent_2 is None:
                continue

            neighbors_actions_1 = [
                agents_by_id[neighbor_id].last_action
                for neighbor_id in agent_1.neighbors
                if agents_by_id[neighbor_id].last_action is not None
            ]

            neighbors_actions_2 = [
                agents_by_id[neighbor_id].last_action
                for neighbor_id in agent_2.neighbors
                if agents_by_id[neighbor_id].last_action is not None
            ]

            pair_results = game.play_repeated_game(
                agent_1,
                agent_2,
                rounds=1,
                verbose=False,
                neighbors_actions_1=neighbors_actions_1,
                neighbors_actions_2=neighbors_actions_2
            )

            for result in pair_results:

                event_number += 1

                event = {
                    "event_timestamp": datetime.now(timezone.utc).isoformat(),
                    "event_number": event_number,
                    "agent_1_id": agent_1.agent_id,
                    "agent_2_id": agent_2.agent_id,
                    **result
                }

                results.append(event)

                if producer is not None:
                    send_interaction_event(producer, event)

            time.sleep(interval_seconds)

    finally:
        if producer is not None:
            close_producer(producer)

    print(f"Continuous simulation finished.")
    print(f"Total events generated: {len(results)}")

    return results
    


# Can Cooperation Survive?
def calculate_simulation_metrics(results):
    total_rounds = len(results)

    if total_rounds == 0:
        return {
            "cooperation_rate": 0,
            "defection_rate": 0,
            "average_score": 0
        }

    total_actions = total_rounds * 2

    cooperative_actions = sum(
        (result["agent_1_action"] == "C")
        + (result["agent_2_action"] == "C")
        for result in results
    )

    defective_actions = total_actions - cooperative_actions

    total_points = sum(
        result["agent_1_score"] + result["agent_2_score"]
        for result in results
    )

    return {
        "cooperation_rate": cooperative_actions / total_actions,
        "defection_rate": defective_actions / total_actions,
        "average_score": total_points / total_actions
    }


