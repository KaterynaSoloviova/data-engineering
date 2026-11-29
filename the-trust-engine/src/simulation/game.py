
class PrisonersDilemma:

    R = 3  # Reward: both cooperate
    T = 4  # Temptation: defect while opponent cooperates
    S = 0  # Sucker: cooperate while opponent defects
    P = 1  # Punishment: both defect

    def play_round(self, agent_1, agent_2, neighbors_actions_1=None, neighbors_actions_2=None):

        decision_1 = agent_1.make_decision(
            agent_2.agent_id,
            neighbors_actions=neighbors_actions_1
        )

        decision_2 = agent_2.make_decision(
            agent_1.agent_id,
            neighbors_actions=neighbors_actions_2
        )

        if decision_1 == "C" and decision_2 == "C":
            score_1 = self.R
            score_2 = self.R

        elif decision_1 == "C" and decision_2 == "D":
            score_1 = self.S
            score_2 = self.T

        elif decision_1 == "D" and decision_2 == "C":
            score_1 = self.T
            score_2 = self.S

        else:
            score_1 = self.P
            score_2 = self.P

        
        # Update scores
        agent_1.score += score_1
        agent_2.score += score_2

        # Update each agent's most recent action
        agent_1.last_action = decision_1
        agent_2.last_action = decision_2

        # Remember opponents' actions
        agent_1.remember(agent_2.agent_id, decision_2)
        agent_2.remember(agent_1.agent_id, decision_1)

        # Update own reputation
        agent_1.update_reputation(decision_1)
        agent_2.update_reputation(decision_2)

        # Rate opponents
        agent_1.rate_agent(agent_2.agent_id, decision_2)
        agent_2.rate_agent(agent_1.agent_id, decision_1)


        return decision_1, decision_2, score_1, score_2


    
    def play_repeated_game(
        self,
        agent_1,
        agent_2,
        rounds=10,
        verbose=True,
        neighbors_actions_1=None,
        neighbors_actions_2=None
    ):
        results = []

        for round_number in range(1, rounds + 1):

            decision_1, decision_2, score_1, score_2 = self.play_round(
                agent_1,
                agent_2,
                neighbors_actions_1=neighbors_actions_1,
                neighbors_actions_2=neighbors_actions_2
            )

            results.append({
                "round": round_number,
                "agent_1_action": decision_1,
                "agent_2_action": decision_2,
                "agent_1_score": score_1,
                "agent_2_score": score_2
            })

            if verbose:
                print(
                    f"Round {round_number}: "
                    f"Agent {agent_1.agent_id} = {decision_1}, "
                    f"Agent {agent_2.agent_id} = {decision_2} | "
                    f"Points: {score_1}, {score_2}"
                )

        return results
