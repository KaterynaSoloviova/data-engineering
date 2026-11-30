# THE TRUST ENGINE
## Can Cooperation Survive in a World Where Betrayal Is Profitable?

THE TRUST ENGINE is a data engineering and behavioral simulation project exploring how trust, reputation, memory, and social influence shape cooperation in connected societies.

The project combines real-world reputation data, experimental human behavior, and an agent-based simulation to investigate the mechanisms that support or undermine cooperation.

It connects two perspectives:

- **Real World:** Analyze observed ratings and human behavior using open datasets.
- **Simulated World:** Build an artificial society where agents interact, remember previous experiences, develop reputations, and influence one another.

The goal is to compare observed patterns with simulated outcomes and explore possible mechanisms behind cooperation. The simulation does not claim to reproduce human behavior exactly.

---

## Research Question

**Can cooperation survive in a society where betrayal can sometimes be more profitable than cooperation?**

### Research Objectives

- Explore real-world reputation patterns in a connected network.
- Analyze human cooperation and defection in repeated Prisoner's Dilemma experiments.
- Investigate how memory and previous interactions influence decisions.
- Test whether reputation encourages cooperation or creates social exclusion.
- Explore how social influence and collective behavior affect individual decisions.
- Compare real-world observations with synthetic simulation outcomes.

---

## Data Sources

### 1. Bitcoin OTC — Stanford SNAP

A real-world directed network of signed trust ratings between users of the Bitcoin OTC platform.

- 5,881 unique users
- 35,592 directed ratings
- Ratings range from -10 to +10
- Data period: November 2010 – January 2016
- 89.99% positive ratings
- 10.01% negative ratings

**Source:** https://snap.stanford.edu/data/soc-sign-bitcoinotc.html

The dataset is used to explore rating distributions, network structure, user activity, and reputation patterns.

Important: Ratings represent user-assigned evaluations. They are not direct observations of cooperation, honesty, or fraud.

### 2. Dryad — Repeated Prisoner's Dilemma Experiment

Experimental human behavior data comparing fixed-partner (FIX) and random-partner (RAND) interactions.

- FIX: 9,200 interaction records
- RAND: 9,600 interaction records
- 188 participant-session records
- 100 rounds per participant-session

**Source:** https://datadryad.org/dataset/doi:10.5061/dryad.37pvmcvmk

Key observed findings:

| Metric | FIX | RAND |
|---|---:|---:|
| Overall cooperation rate | 56.10% | 28.52% |
| Mutual cooperation | 45.35% | 8.44% |
| Cooperation in first 10 rounds | 51.96% | 40.10% |
| Cooperation in last 10 rounds | 61.63% | 26.67% |

The analysis also found that cooperation was associated with the opponent's previous action:

- FIX: 82.91% cooperation after an opponent cooperated, compared with 21.92% after defection.
- RAND: 34.50% after cooperation, compared with 25.82% after defection.

These are observed associations, not proof of causation. In RAND, the previous opponent may differ from the current opponent.

### 3. Agent-Based Simulation

A synthetic environment in which agents repeatedly play the Prisoner's Dilemma.

Agents have:

- Individual strategies
- Memory of previous interactions
- Reputation scores
- Personal trust scores
- Social connections
- Social influence on decisions

The simulation generates interaction events that can be streamed through Kafka and analyzed separately from real-world datasets.

---

## Five Simulation Experiments

All five experiments use a shared simulation framework.

### Experiment 1 — Can Cooperation Survive?

Investigates how different initial proportions of cooperative and defecting agents affect outcomes.

The experiment uses fixed strategies, so it measures the effect of population composition rather than the emergence of cooperation.

### Experiment 2 — The Cost of Betrayal

Explores how memory depth influences future decisions.

The implemented memory strategy is a modified Tit-for-Tat-like strategy: an agent defects if it observes at least one defection within its recent memory window.

It is not classical Tit for Tat. Greater memory depth makes this implementation more punitive.

### Experiment 3 — Reputation Matters

Tests whether reputation influence changes partner selection and cooperation outcomes.

The initial exploratory experiment uses one stochastic run per reputation-influence setting. Results should not be interpreted as statistically conclusive.

### Experiment 4 — The Collective Mind

Investigates how social influence affects individual decisions.

Agents may follow the majority behavior of their social neighbors.

Across 30 simulation runs per setting, mean cooperation increased from 48% with no social influence to 79% with maximum social influence.

This result applies to the tested network configuration and model assumptions. Neighbor actions are collected before the repeated game and are not dynamically refreshed during every round.

### Experiment 5 — The Reputation Trap

Investigates whether an unfair negative reputation signal can reduce trust and isolate an agent.

In the tested scenario:

- Average target-involving interactions decreased from 29.00 to 22.33.
- Average trust in the target decreased from 7.25 to 4.08.
- Cooperation remained at 100%.

All agents were configured as fixed cooperators, so unchanged cooperation was expected by design. The experiment demonstrates a possible social-exclusion effect, not a collapse of cooperation.

---

## Key Findings

### Real-World Trust Network

- Positive ratings account for 89.99% of Bitcoin OTC ratings.
- A small number of users receive or provide a disproportionately large number of ratings.
- Total network degree has a weak positive Spearman correlation with mean rating (+0.203).

### Human Cooperation

- The FIX treatment has a higher cooperation rate than RAND.
- Cooperation in FIX increased between the first and last 10 rounds, while it decreased in RAND.
- Previous opponent behavior is strongly associated with subsequent decisions in FIX.

### Synthetic Society

- Increasing memory depth reduces cooperation in the tested modified memory strategy.
- Social influence increases average cooperation in the tested configuration.
- An unfair negative reputation signal can reduce trust and interactions with a target agent, even when that agent continues to cooperate.

Simulation findings are exploratory and depend on implementation choices, initial conditions, and network structure.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data ingestion, analysis, and simulation |
| Pandas / NumPy | Data processing and numerical analysis |
| NetworkX | Trust network analysis |
| Apache Kafka | Streaming simulated interaction events |
| Snowflake | Cloud data storage |
| dbt | Data transformation, modeling, and testing |
| Apache Airflow | Pipeline orchestration |
| Streamlit | Interactive dashboard |
| Docker | Local service environments |
| Git / GitHub | Version control |

---

## Data Engineering Architecture

The project combines batch processing and event streaming.

1. **Data ingestion:** Load Bitcoin OTC and Dryad datasets.
2. **Data processing:** Clean, validate, and prepare datasets using Python and Pandas.
3. **Storage:** Load structured data into Snowflake.
4. **Transformation:** Build and test analytical models using dbt.
5. **Simulation:** Generate synthetic agent interaction events.
6. **Streaming:** Publish and consume interaction events using Apache Kafka.
7. **Orchestration:** Use Airflow to coordinate data checks and dbt execution.
8. **Visualization:** Present real-world, experimental, and simulation results in Streamlit.

The real-world datasets and synthetic simulation events are kept conceptually separate.

---

## Project Structure

```text
the-trust-engine/
├── airflow/
│   ├── dags/
│   ├── plugins/
│   ├── Dockerfile
│   └── docker-compose.yml
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── simulation/
├── docs/
│   └── figures/
├── kafka/
├── notebooks/
├── src/
│   ├── analysis/
│   ├── ingestion/
│   ├── simulation/
│   ├── streaming/
│   └── transformation/
├── tests/
├── trust_engine_dbt/
│   ├── analyses/
│   ├── macros/
│   ├── models/
│   ├── seeds/
│   ├── snapshots/
│   └── tests/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

Raw and processed datasets, local credentials, private keys, and generated local files are excluded from version control where appropriate.

---

## Running the Project

### Prerequisites

- Python
- Docker Desktop
- Git
- Access to a configured Snowflake account for the cloud data pipeline

### 1. Start the Streamlit Dashboard

From the project root:

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

The dashboard will be available at:

http://localhost:8501

The processed datasets and simulation result CSV files must be available in the expected local data directories.

### 2. Start Kafka

From the project root:

```bash
docker compose up -d
```

This starts the local Kafka broker.

### 3. Start Airflow

From the project root:

```bash
docker compose -f airflow/docker-compose.yml up -d --build
```

Airflow's local web interface is available at:

http://localhost:8080

The Airflow pipeline checks data files, validates CSV schemas and data quality, and runs dbt build.

Snowflake authentication requires a locally configured profile and private key. Credentials and private keys must not be committed to Git.

---

## Research Limitations

- Bitcoin OTC ratings are reputation signals, not direct observations of cooperation, honesty, or fraud.
- Dryad data comes from a controlled experimental setting and should not be generalized to the entire population.
- Observed associations do not automatically establish causal relationships.
- Simulation outcomes depend on model assumptions, strategy definitions, network structure, and initial conditions.
- Some experiments use exploratory configurations or a limited number of simulation settings.
- The synthetic society is a simplified model, not an exact reproduction of real human behavior.

---

## Project Status

**Project implementation completed.**

- [x] Data discovery and quality checks
- [x] Bitcoin OTC network analysis
- [x] Dryad human behavior analysis
- [x] Five agent-based simulation experiments
- [x] Kafka producer and consumer
- [x] Snowflake connection and data loading setup
- [x] dbt models and build
- [x] Airflow orchestration
- [x] Streamlit dashboard
- [x] Git version control and project documentation

**THE TRUST ENGINE — Exploring the conditions under which cooperation can survive in a connected society.**