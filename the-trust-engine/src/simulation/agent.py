
class Agent:

    def __init__(self, agent_id, strategy):
        self.agent_id = agent_id
        self.strategy = strategy
        self.score = 0

        # Agent's own reputation
        self.reputation = 0

        # History of opponents' actions
        self.memory = {}

        # Agent's personal ratings of other agents
        self.trust_scores = {}


    def make_decision(self, opponent_id):
        if self.strategy == "TFT":
            opponent_history = self.memory.get(opponent_id, [])
            if len(opponent_history) == 0:
                return "C"
            return opponent_history[-1]
        return self.strategy


    def remember(self, opponent_id, opponent_action):
        if opponent_id not in self.memory:
            self.memory[opponent_id] = []
        self.memory[opponent_id].append(opponent_action)


    def update_reputation(self, own_action):
        if own_action == "C":
            self.reputation += 1
        elif own_action == "D":
            self.reputation -= 1


    def rate_agent(self, other_agent_id, opponent_action):
        if other_agent_id not in self.trust_scores:
            self.trust_scores[other_agent_id] = 0

        if opponent_action == "C":
            self.trust_scores[other_agent_id] += 1
        elif opponent_action == "D":
            self.trust_scores[other_agent_id] -= 1
