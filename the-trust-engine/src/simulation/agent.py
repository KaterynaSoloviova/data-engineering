
import random

class Agent:

    def __init__(self, agent_id, strategy, memory_depth=1, social_influence=0):
        self.agent_id = agent_id
        self.strategy = strategy
        self.memory_depth = memory_depth
        self.social_influence = social_influence
        self.score = 0

        # Agent's own reputation
        self.reputation = 0

        # History of opponents' actions
        self.memory = {}

        # Agent's personal ratings of other agents
        self.trust_scores = {}

        # Social network connections
        self.neighbors = []

        # Agent's most recent action
        self.last_action = None


    
    
    def make_decision(self, opponent_id, neighbors_actions=None):

        # First, calculate the agent's individual decision
        if self.strategy == "TFT":
            opponent_history = self.memory.get(opponent_id, [])
            if len(opponent_history) == 0:
                individual_decision = "C"
            else:
                recent_history = opponent_history[-self.memory_depth:]
                if "D" in recent_history:
                    individual_decision = "D"
                else:
                    individual_decision = "C"
        else:
            individual_decision = self.strategy

        # If social influence is disabled, use individual decision
        if self.social_influence == 0:
            return individual_decision
        
        # If there is no information about neighbors, use individual decision
        if not neighbors_actions:
            return individual_decision

        # Calculate the proportion of cooperation among neighbors
        cooperation_rate = (
            neighbors_actions.count("C") / len(neighbors_actions)
        )

        # Calculate social influence threshold
        social_probability = self.social_influence


        if random.random() < social_probability:
            if cooperation_rate > 0.5:
                return "C"
            elif cooperation_rate < 0.5:
                return "D"

        return individual_decision




    def remember(self, opponent_id, opponent_action):
        if opponent_id not in self.memory:
            self.memory[opponent_id] = []
        self.memory[opponent_id].append(opponent_action)


    def update_reputation(self, own_action):
        if own_action == "C":
            self.reputation += 1
        elif own_action == "D":
            self.reputation -= 1

    def receive_unfair_negative_rating(self, penalty=5):
        """
        Apply an unfair negative reputation penalty.
        """
        self.reputation -= penalty        


    def rate_agent(self, other_agent_id, opponent_action):
        if other_agent_id not in self.trust_scores:
            self.trust_scores[other_agent_id] = 0

        if opponent_action == "C":
            self.trust_scores[other_agent_id] += 1
        elif opponent_action == "D":
            self.trust_scores[other_agent_id] -= 1


    
    def update_trust_from_social_information(
        self,
        other_agent_id,
        negative_signal,
        penalty=2
    ):
        """
        Update personal trust after receiving social information.
        """
        if other_agent_id not in self.trust_scores:
            self.trust_scores[other_agent_id] = 0

        if negative_signal:
            self.trust_scores[other_agent_id] -= penalty
        
