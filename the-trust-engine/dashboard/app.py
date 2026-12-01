
from pathlib import Path

import pandas as pd
import streamlit as st


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

# Get the root directory of the project.
# This allows us to build file paths independently
# of the directory from which Streamlit is launched.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Directory containing cleaned datasets.
DATA_DIR = PROJECT_ROOT / "data" / "processed"

# Directory containing simulation experiment results.
SIMULATION_DIR = PROJECT_ROOT / "data" / "simulation"


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

# Configure the browser tab and dashboard layout.
st.set_page_config(
    page_title="THE TRUST ENGINE",
    page_icon="🤝",
    layout="wide"
)


# ==================================================
# 3. DATA LOADING
# ==================================================

@st.cache_data
def load_data(file_path):
    """
    Load a CSV file into a pandas DataFrame.

    Streamlit caches the result so that the same file
    does not need to be loaded again on every interaction.
    """
    return pd.read_csv(file_path)


# ==================================================
# 4. DASHBOARD HEADER
# ==================================================

# Display the project title and main research question.
st.title("🤝 THE TRUST ENGINE")

st.subheader(
    "Can cooperation survive in a world where betrayal is profitable?"
)

st.caption(
    "Exploring trust, human cooperation, reputation and social influence."
)


# ==================================================
# 5. MAIN DASHBOARD SECTIONS
# ==================================================

# Create three tabs for the three perspectives of the project:
# real-world trust, human experimental behavior and synthetic agents.
real_world_tab, human_behavior_tab, synthetic_society_tab = st.tabs(
    [
        "🌐 Real-World Trust",
        "👥 Human Behavior",
        "🤖 Synthetic Society"
    ]
)


# ==================================================
# TAB 1. REAL-WORLD TRUST — BITCOIN OTC
# ==================================================

with real_world_tab:

    # Introduce the real-world dataset.
    st.header("Bitcoin OTC Trust Network")

    st.write(
        "Exploring real-world user ratings and relationships "
        "in the Bitcoin OTC network."
    )

    # Define the path to the processed Bitcoin OTC dataset.
    bitcoin_file = DATA_DIR / "bitcoin_otc.csv"

    # Check whether the dataset exists before loading it.
    if bitcoin_file.exists():

        # Load the processed dataset.
        bitcoin_df = load_data(bitcoin_file)

        # Make sure ratings are numeric.
        # Invalid values are converted to missing values.
        bitcoin_df["rating"] = pd.to_numeric(
            bitcoin_df["rating"],
            errors="coerce"
        )

        # Remove rows without a valid rating.
        bitcoin_df = bitcoin_df.dropna(subset=["rating"])

        # --------------------------------------------------
        # 1.1. DATASET OVERVIEW
        # --------------------------------------------------

        # Calculate the number of ratings and unique users.
        total_ratings = len(bitcoin_df)

        unique_users = pd.unique(
            pd.concat([
                bitcoin_df["source"],
                bitcoin_df["target"]
            ])
        ).size

        # Count positive and negative ratings.
        positive_count = (bitcoin_df["rating"] > 0).sum()
        negative_count = (bitcoin_df["rating"] < 0).sum()

        # Calculate the percentage of each rating type.
        positive_rate = positive_count / total_ratings * 100
        negative_rate = negative_count / total_ratings * 100

        # Display the main dataset metrics in four columns.
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Ratings", f"{total_ratings:,}")
        col2.metric("Unique Users", f"{unique_users:,}")
        col3.metric("Positive Ratings", f"{positive_rate:.2f}%")
        col4.metric("Negative Ratings", f"{negative_rate:.2f}%")

        st.divider()

        # --------------------------------------------------
        # 1.2. RATING DISTRIBUTION
        # --------------------------------------------------

        # Compare the number of positive and negative ratings.
        st.subheader("Rating Distribution")

        rating_counts = pd.Series({
            "Positive": positive_count,
            "Negative": negative_count
        })

        st.bar_chart(rating_counts)

        st.divider()

        # --------------------------------------------------
        # 1.3. NETWORK ANALYSIS
        # --------------------------------------------------

        st.subheader("Network Analysis")

        # Divide the section into two columns.
        col1, col2 = st.columns(2)

        # Count how many ratings each user received.
        # The target column represents the user receiving a rating.
        with col1:

            st.write("Top 10 Most Rated Users")

            top_rated = (
                bitcoin_df["target"]
                .value_counts()
                .head(10)
            )

            st.bar_chart(top_rated)

        # Count how many ratings each user gave.
        # The source column represents the user giving a rating.
        with col2:

            st.write("Top 10 Most Active Raters")

            top_raters = (
                bitcoin_df["source"]
                .value_counts()
                .head(10)
            )

            st.bar_chart(top_raters)

        st.divider()


        # --------------------------------------------------
        # 1.4. CORRELATION ANALYSIS
        # --------------------------------------------------

        st.subheader("Network Activity & Reputation Correlation")

        # Calculate network activity and reputation metrics per user.
        user_activity = pd.concat([
            bitcoin_df.groupby("source").size().rename("out_degree"),
            bitcoin_df.groupby("target").size().rename("in_degree")
        ], axis=1).fillna(0)

       
        # Calculate the average rating received by each user.
        mean_rating = (
            bitcoin_df.groupby("target")["rating"]
            .mean()
            .rename("mean_rating")
        )

        # Calculate the positive rating rate received by each user.
        positive_rate = (
            bitcoin_df.assign(
                is_positive=(bitcoin_df["rating"] > 0).astype(int)
            )
            .groupby("target")["is_positive"]
            .mean()
            .rename("positive_rate")
        )


        # Combine all metrics into one DataFrame.
        user_metrics = user_activity.join(
            mean_rating,
            how="left"
        ).join(
            positive_rate,
            how="left"
        )

        # Calculate total network degree.
        user_metrics["total_degree"] = (
            user_metrics["in_degree"] +
            user_metrics["out_degree"]
        )

        # Calculate the correlation matrix using Spearman's method.
        correlation_matrix = user_metrics[
            ["in_degree", "out_degree", "mean_rating", "positive_rate"]
        ].corr(method="spearman")

        # Display the correlation heatmap.
        st.write("Spearman Correlation Matrix")

        st.dataframe(
            correlation_matrix.style
            .format("{:.3f}")
            .background_gradient(cmap="RdYlGn", vmin=-1, vmax=1),
            use_container_width=True
        )

        # Calculate two selected relationships.
        activity_reputation_corr = user_metrics[
            ["total_degree", "mean_rating"]
        ].corr(method="spearman").iloc[0, 1]

        rating_positive_corr = user_metrics[
            ["mean_rating", "positive_rate"]
        ].corr(method="spearman").iloc[0, 1]

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Degree vs Mean Rating",
            f"{activity_reputation_corr:.3f}"
        )

        col2.metric(
            "Mean Rating vs Positive Rate",
            f"{rating_positive_corr:.3f}"
        )

        st.markdown("""
        **How to interpret Spearman correlation:**

        - Values close to +1 indicate a strong positive relationship.
        - Values close to -1 indicate a strong negative relationship.
        - Values close to 0 indicate a weak or no monotonic relationship.

        **Key observation:** Network activity has only a weak positive
        relationship with average reputation, while average rating
        has a stronger positive relationship with positive rating rate.

        **Note:** Correlation shows association, not causation.
        """)

        with st.expander("Spearman correlation formula and explanation"):

            st.latex(
                r"\\rho = 1 - \\frac{6\\sum d_i^2}{n(n^2-1)}"
            )

            st.write(
                "Spearman correlation measures the relationship "
                "between two variables using their ranks."
            )

            st.write(
                "d_i is the difference between the two ranks "
                "for user i, and n is the number of users. "
                "This simplified formula assumes there are no tied ranks."
            )


        # --------------------------------------------------
        # 1.4. KEY FINDINGS
        # --------------------------------------------------

        # Explain the main observations from the Bitcoin OTC analysis.
        st.subheader("Key Findings")

        st.markdown("""
        - **Predominantly positive ratings:** 89.99% of all ratings are
          positive, while 10.01% are negative.

        - **Uneven rating distribution:** Some users receive substantially
          more ratings than others, suggesting that activity and visibility
          vary across the network.

        - **Network centrality and reputation:** More connected users tend
          to have slightly higher average ratings, but the relationship
          is weak.

        **Important limitation:** Bitcoin OTC ratings represent user-assigned
        trust evaluations, not direct observations of cooperation, honesty,
        or fraudulent behavior. These patterns should not be interpreted
        as proof of a user's actual trustworthiness.
        """)

        st.divider()

        # --------------------------------------------------
        # 1.5. PROCESSED DATA PREVIEW
        # --------------------------------------------------

        # Allow users to inspect the first rows of the processed dataset.
        with st.expander("Explore processed Bitcoin OTC data"):

            st.dataframe(bitcoin_df.head(10))

    else:

        # Display an error if the processed dataset is missing.
        st.error(f"Dataset not found: {bitcoin_file}")


# ==================================================
# TAB 2. HUMAN BEHAVIOR — DRYAD EXPERIMENT
# ==================================================

with human_behavior_tab:

    # Introduce the human behavior experiment.
    st.header("Human Behavior — Dryad Experiment")

    st.write(
        "Exploring how repeated interactions and previous opponent "
        "actions relate to human cooperation."
    )

    # Define paths to the two processed experimental datasets.
    fix_file = DATA_DIR / "dryad_fix.csv"
    rand_file = DATA_DIR / "dryad_rand.csv"

    # Continue only if both datasets are available.
    if fix_file.exists() and rand_file.exists():

        # Load the FIX and RAND datasets.
        fix_df = load_data(fix_file)
        rand_df = load_data(rand_file)

        # --------------------------------------------------
        # 2.1. COOPERATION RATE
        # --------------------------------------------------

        # Calculate the percentage of cooperative actions.
        # C = Cooperation.
        # D = Defection.
        fix_cooperation = (
            (fix_df["action_player"] == "C").mean() * 100
        )

        rand_cooperation = (
            (rand_df["action_player"] == "C").mean() * 100
        )

        # Display both cooperation rates side by side.
        col1, col2 = st.columns(2)

        col1.metric(
            "FIX Cooperation Rate",
            f"{fix_cooperation:.2f}%"
        )

        col2.metric(
            "RAND Cooperation Rate",
            f"{rand_cooperation:.2f}%"
        )

        st.divider()

        # --------------------------------------------------
        # 2.2. COOPERATION RATE COMPARISON
        # --------------------------------------------------

        st.subheader("Cooperation Rate Comparison")

        # Create a small DataFrame for the comparison chart.
        cooperation_data = pd.DataFrame({
            "Treatment": ["FIX", "RAND"],
            "Cooperation Rate": [
                fix_cooperation,
                rand_cooperation
            ]
        })

        # Display the cooperation rate for each treatment.
        st.bar_chart(
            cooperation_data,
            x="Treatment",
            y="Cooperation Rate"
        )

        st.divider()

        # --------------------------------------------------
        # 2.3. COOPERATION OVER ROUNDS
        # --------------------------------------------------

        st.subheader("Cooperation Over Rounds")

        # Use the chart generated during the earlier data analysis.
        rounds_chart = (
            PROJECT_ROOT
            / "docs"
            / "figures"
            / "dryad_cooperation_over_rounds.png"
        )

        # Display the chart if the image file exists.
        if rounds_chart.exists():

            st.image(
                str(rounds_chart),
                caption="Cooperation rate across rounds: FIX vs RAND",
                use_container_width=True
            )

        else:

            # Inform the user if the chart image cannot be found.
            st.warning("Cooperation over rounds chart not found.")

        st.divider()

        # --------------------------------------------------
        # 2.4. RESPONSE TO PREVIOUS OPPONENT ACTION
        # --------------------------------------------------

        st.subheader("Response to Previous Opponent Action")

        # These values come from the earlier analysis of previous
        # opponent actions and the player's subsequent cooperation.
        response_data = pd.DataFrame({
            "Previous Opponent Action": [
                "Cooperation",
                "Defection"
            ],
            "FIX": [82.91, 21.92],
            "RAND": [34.50, 25.82]
        })

        # Compare FIX and RAND responses in the same chart.
        st.bar_chart(
            response_data,
            x="Previous Opponent Action",
            y=["FIX", "RAND"]
        )

        st.divider()

        # --------------------------------------------------
        # 2.5. KEY FINDINGS
        # --------------------------------------------------

        # Summarize the main observations from the Dryad experiment.
        st.subheader("Key Findings")

        st.markdown("""
        - **Repeated interactions are associated with higher cooperation:**
          Players in the FIX treatment cooperated more frequently (56.10%)
          than players in the RAND treatment (28.52%).

        - **Different cooperation patterns over time:**
          In FIX, cooperation increased from 51.96% in the first 10 rounds
          to 61.63% in the last 10 rounds. In RAND, it decreased from
          40.10% to 26.67%.

        - **Strong response to previous opponent behavior in FIX:**
          Cooperation after a previous opponent's cooperative action was
          82.91%, compared with 21.92% after defection.

        - **Weaker association in RAND:**
          The corresponding cooperation rates were 34.50% and 25.82%.

        **Important limitation:** These findings describe patterns in the
        observed experimental data. They do not prove that repeated
        interactions alone cause higher cooperation. In RAND, the previous
        opponent may differ from the current opponent.
        """)

    else:

        # Display an error if one or both processed datasets are missing.
        st.error("Dryad processed datasets not found.")


# ==================================================
# TAB 3. SYNTHETIC SOCIETY — AGENT-BASED SIMULATION
# ==================================================

with synthetic_society_tab:

    # Introduce the synthetic society and its five experiments.
    st.header("Synthetic Society")

    st.write(
        "Exploring agent behavior through five simulation experiments."
    )


    
    # --------------------------------------------------
    # 3.1. LOAD SIMULATION RESULTS
    # --------------------------------------------------

    # Define paths to the summary files of all five experiments.
    experiment_files = {
        "experiment_1": SIMULATION_DIR / "experiment_1_results.csv",
        "experiment_2": SIMULATION_DIR / "experiment_2_results.csv",
        "experiment_3": SIMULATION_DIR / "experiment_3_results.csv",
        "experiment_4": SIMULATION_DIR / "experiment_4_results.csv",
        "experiment_5": SIMULATION_DIR / "experiment_5_results.csv",
    }

    # Define paths to detailed results from repeated simulation runs.
    all_runs_files = {
        "experiment_4": SIMULATION_DIR / "experiment_4_all_runs.csv",
        "experiment_5": SIMULATION_DIR / "experiment_5_all_runs.csv",
    }

    # Check that all required summary files exist.
    missing_files = [
        str(path)
        for path in experiment_files.values()
        if not path.exists()
    ]

    if missing_files:
        st.error("Some simulation result files are missing:")
        for file_name in missing_files:
            st.write(file_name)

    else:

        # Load all five experiment summary datasets.
        exp1_df = load_data(experiment_files["experiment_1"])
        exp2_df = load_data(experiment_files["experiment_2"])
        exp3_df = load_data(experiment_files["experiment_3"])
        exp4_df = load_data(experiment_files["experiment_4"])
        exp5_df = load_data(experiment_files["experiment_5"])

        # Load detailed runs for experiments 4 and 5.
        exp4_runs = load_data(all_runs_files["experiment_4"])
        exp5_runs = load_data(all_runs_files["experiment_5"])


        # ==================================================
        # EXPERIMENT 1. CAN COOPERATION SURVIVE?
        # ==================================================

        st.divider()
        st.header("Experiment 1 — Can Cooperation Survive?")

        st.write(
            "Investigating how the initial proportion of cooperative "
            "agents relates to final cooperation and average payoff."
        )

        # Compare initial and final cooperation rates.
        st.subheader("Initial vs Final Cooperation")

        st.line_chart(
            exp1_df,
            x="initial_cooperation_rate",
            y="final_cooperation_rate"
        )

        # Display defection rates and average scores separately.
        col1, col2 = st.columns(2)

        with col1:
            st.write("Final Defection Rate")
            st.bar_chart(
                exp1_df,
                x="initial_cooperation_rate",
                y="defection_rate"
            )

        with col2:
            st.write("Average Agent Score")
            st.bar_chart(
                exp1_df,
                x="initial_cooperation_rate",
                y="average_score"
            )

        st.markdown("""
        **Key Finding:** The final cooperation rate follows the initial
        proportion of cooperative agents in this experiment.

        **Interpretation:** This experiment describes how different
        initial population compositions affect outcomes when agents
        follow fixed strategies.

        **Limitation:** Agents do not adapt their strategies here.
        Therefore, this experiment does not demonstrate that cooperation
        emerges spontaneously or survives among adaptive agents.
        """)


        # ==================================================
        # EXPERIMENT 2. THE COST OF BETRAYAL
        # ==================================================

        st.divider()
        st.header("Experiment 2 — The Cost of Betrayal")

        st.write(
            "Investigating how memory depth and responses to previous "
            "defection relate to cooperation."
        )

        # Compare cooperation rates across different memory depths.
        st.subheader("Memory Depth vs Cooperation")

        st.line_chart(
            exp2_df,
            x="memory_depth",
            y="cooperation_rate"
        )

        # Display the detailed results for each memory configuration.
        with st.expander("Explore Experiment 2 results"):
            st.dataframe(exp2_df)

        st.markdown("""
        **Key Finding:** In this simulation, cooperation decreased as
        memory depth increased.

        **Interpretation:** The custom memory strategy becomes more
        punitive when it considers a longer history of previous actions.

        **Limitation:** This is a modified Tit for Tat strategy, not
        classical Tit for Tat. An agent defects if any defection appears
        in its recent memory window. The result is based on one
        experimental configuration.
        """)


        # ==================================================
        # EXPERIMENT 3. REPUTATION MATTERS
        # ==================================================

        st.divider()
        st.header("Experiment 3 — Reputation Matters")

        st.write(
            "Investigating whether reputation-based partner selection "
            "can influence cooperation and agent performance."
        )

        # Compare cooperation rates at different reputation influence levels.
        st.subheader("Reputation Influence vs Cooperation")

        st.line_chart(
            exp3_df,
            x="reputation_influence",
            y="cooperation_rate"
        )

        # Display defection rates and average scores.
        col1, col2 = st.columns(2)

        with col1:
            st.write("Defection Rate")
            st.bar_chart(
                exp3_df,
                x="reputation_influence",
                y="defection_rate"
            )

        with col2:
            st.write("Average Agent Score")
            st.bar_chart(
                exp3_df,
                x="reputation_influence",
                y="average_score"
            )

        st.markdown("""
        **Key Finding:** Cooperation and average score varied across
        reputation influence settings.

        **Interpretation:** Reputation can affect partner selection
        and therefore influence interaction outcomes in the simulation.

        **Limitation:** These results come from a single stochastic
        run for each setting. They should be treated as exploratory,
        not as statistically established evidence.
        """)


        # ==================================================
        # EXPERIMENT 4. THE COLLECTIVE MIND
        # ==================================================

        st.divider()
        st.header("Experiment 4 — The Collective Mind")

        st.write(
            "Investigating how social influence and neighborhood behavior "
            "affect individual cooperation."
        )

        # Show average cooperation across different social influence levels.
        st.subheader("Social Influence vs Average Cooperation")

        st.line_chart(
            exp4_df,
            x="social_influence",
            y="cooperation_mean"
        )

        # Display mean cooperation and its standard deviation.
        st.write("Summary of 30 Simulation Runs")
        st.dataframe(exp4_df)

        # Use individual simulation runs to inspect variation.
        st.subheader("Cooperation Across Individual Runs")

        st.scatter_chart(
            exp4_runs,
            x="social_influence",
            y="cooperation_rate",
            color="social_influence"
        )

        st.markdown("""
        **Key Finding:** Average cooperation increased from approximately
        48% to 79% as social influence increased from 0 to 1.

        **Interpretation:** Agents were more likely to cooperate when
        neighborhood behavior had greater influence on their decisions.
        This suggests that social influence can support collective
        cooperation in this simulated society.

        **Limitation:** The results come from 30 runs using one network
        configuration. Neighbor actions are collected before the repeated
        game and are not dynamically refreshed during every round.
        """)

        with st.expander("Explore all Experiment 4 simulation runs"):
            st.dataframe(exp4_runs)


        # ==================================================
        # EXPERIMENT 5. THE REPUTATION TRAP
        # ==================================================

        st.divider()
        st.header("Experiment 5 — The Reputation Trap")

        st.write(
            "Investigating whether an unfair negative reputation signal "
            "can reduce trust and social interaction."
        )

        # Compare the Control and Reputation Trap scenarios.
        st.subheader("Scenario Comparison")

        col1, col2 = st.columns(2)

        with col1:
            st.write("Average Target Interactions")
            st.bar_chart(
                exp5_df,
                x="scenario",
                y="target_selections_mean"
            )

        with col2:
            st.write("Average Trust in Target")
            st.bar_chart(
                exp5_df,
                x="scenario",
                y="average_trust_mean"
            )

        # Compare cooperation in both scenarios.
        st.subheader("Cooperation Rate by Scenario")

        st.bar_chart(
            exp5_df,
            x="scenario",
            y="cooperation_mean"
        )

        # Inspect variation across individual simulation runs.
        st.subheader("Trust Across Individual Simulation Runs")

        st.scatter_chart(
            exp5_runs,
            x="simulation_id",
            y="average_trust_in_target",
            color="scenario"
        )

        # Display the detailed results from all runs.
        with st.expander("Explore all Experiment 5 simulation runs"):
            st.dataframe(exp5_runs)

        st.markdown("""
        **Key Finding:** The Reputation Trap scenario reduced average
        target interactions and average trust compared with the Control.

        **Interpretation:** An unfair negative reputation signal can
        contribute to reduced trust and social exclusion, even when
        agents continue to cooperate.

        **Important limitation:** All agents in this experiment were
        programmed to cooperate. Therefore, the unchanged cooperation
        rate does not demonstrate that reputation traps cannot destroy
        cooperation. This experiment measures trust and interaction
        patterns under the current model assumptions.
        """)


        # ==================================================
        # 3.2. SIMULATION DATA OVERVIEW
        # ==================================================

        # Allow users to inspect the summary results of all experiments.
        st.divider()
        st.subheader("Simulation Data Overview")

        with st.expander("View all five experiment summary datasets"):

            st.write("Experiment 1")
            st.dataframe(exp1_df)

            st.write("Experiment 2")
            st.dataframe(exp2_df)

            st.write("Experiment 3")
            st.dataframe(exp3_df)

            st.write("Experiment 4")
            st.dataframe(exp4_df)

            st.write("Experiment 5")
            st.dataframe(exp5_df)

