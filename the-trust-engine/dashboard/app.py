
from pathlib import Path

import altair as alt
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


# Presentation palette for the Bitcoin OTC page.
PURPLE = "#9B59B6"
ORANGE = "#E67E22"
INK = "#000000"


def with_presentation_type(chart):
    """Large black labels so the charts can be read from the back of a room."""
    return (
        chart
        .configure(background="#FFFFFF")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=INK,
            titleColor=INK,
            labelFontSize=16,
            titleFontSize=17,
            labelFontWeight="bold",
            titleFontWeight="bold",
            domainColor=INK,
            tickColor=INK,
            gridColor="#E4E4E4",
        )
        .configure_legend(
            labelColor=INK,
            labelFontSize=18,
            labelFontWeight="bold",
            symbolSize=180,
        )
    )


def rank_bar_chart(counts, bar_color, x_step=None):
    """Horizontal ranking chart with readable user labels."""
    frame = counts.rename_axis("user").reset_index(name="ratings")
    frame["user"] = frame["user"].astype(str)

    x_scale = alt.Undefined
    x_axis = alt.Axis(labelFontSize=16, titleFontSize=17)
    if x_step is not None:
        top = int(frame["ratings"].max())
        upper = x_step * ((top + x_step - 1) // x_step)
        if upper == top:
            upper += x_step
        x_scale = alt.Scale(domain=[0, upper])
        x_axis = alt.Axis(
            values=list(range(0, upper + 1, x_step)),
            labelAngle=-90,
            labelAlign="right",
            labelBaseline="middle",
            labelPadding=6,
            titlePadding=12,
            labelFontSize=15,
            titleFontSize=17,
        )

    return with_presentation_type(
        alt.Chart(frame)
        .mark_bar(color=bar_color, cornerRadiusEnd=3)
        .encode(
            x=alt.X(
                "ratings:Q",
                title="Number of ratings",
                scale=x_scale,
                axis=x_axis,
            ),
            y=alt.Y(
                "user:N",
                sort=frame["user"].tolist(),
                title=None,
                axis=alt.Axis(labelFontSize=16),
            ),
            tooltip=[
                alt.Tooltip("user:N", title="User"),
                alt.Tooltip("ratings:Q", title="Ratings", format=","),
            ],
        )
        .properties(height=400)
    )


def correlation_heatmap(matrix):
    """Spearman matrix with short labels and values printed on each cell."""
    labels = {
        "in_degree": "Received",
        "out_degree": "Given",
        "mean_rating": "Avg. rating",
        "positive_rate": "% positive",
    }
    order = list(labels.values())
    named = matrix.rename(index=labels, columns=labels)
    long = (
        named
        .reset_index(names="row")
        .melt(id_vars="row", var_name="column", value_name="rho")
    )

    base = alt.Chart(long).encode(
        x=alt.X(
            "column:N",
            sort=order,
            title=None,
            axis=alt.Axis(labelAngle=0, labelPadding=10, labelFontSize=16),
        ),
        y=alt.Y(
            "row:N",
            sort=order,
            title=None,
            axis=alt.Axis(labelFontSize=16),
        ),
    )
    cells = base.mark_rect(cornerRadius=6).encode(
        color=alt.Color(
            "rho:Q",
            title="Spearman ρ",
            scale=alt.Scale(
                domain=[-0.4, 0, 1],
                range=[ORANGE, "#E8E4DC", PURPLE],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("row:N", title="Row"),
            alt.Tooltip("column:N", title="Column"),
            alt.Tooltip("rho:Q", title="Spearman ρ", format=".3f"),
        ],
    )
    numbers = base.mark_text(fontSize=20, fontWeight="bold").encode(
        text=alt.Text("rho:Q", format=".2f"),
        color=alt.condition(
            "datum.rho > 0.45",
            alt.value("#FFFFFF"),
            alt.value(INK),
        ),
    )
    return with_presentation_type(
        (cells + numbers).properties(height=340)
    )


def treatment_color():
    """FIX in purple and RAND in orange, matching the Bitcoin OTC palette."""
    return alt.Color(
        "Treatment:N",
        title=None,
        scale=alt.Scale(domain=["FIX", "RAND"], range=[PURPLE, ORANGE]),
        legend=alt.Legend(
            orient="bottom",
            labelFontSize=18,
            labelFontWeight="bold",
        ),
    )


def cooperation_comparison_chart(fix_rate, rand_rate):
    """Two bars comparing overall cooperation in FIX and RAND."""
    frame = pd.DataFrame({
        "Treatment": ["FIX", "RAND"],
        "Rate": [fix_rate, rand_rate],
    })
    frame["Label"] = frame["Rate"].map(lambda value: f"{value:.2f}%")
    base = alt.Chart(frame).encode(
        x=alt.X(
            "Rate:Q",
            title="Cooperation rate (%)",
            scale=alt.Scale(domain=[0, 60]),
            axis=alt.Axis(
                values=list(range(0, 61, 10)),
                labelFontSize=16,
                titleFontSize=17,
            ),
        ),
        y=alt.Y(
            "Treatment:N",
            sort=["FIX", "RAND"],
            title=None,
            axis=alt.Axis(labelFontSize=16),
        ),
    )
    bars = base.mark_bar(cornerRadiusEnd=3).encode(
        color=treatment_color(),
        tooltip=[
            alt.Tooltip("Treatment:N"),
            alt.Tooltip("Label:N", title="Cooperation rate"),
        ],
    )
    labels = base.mark_text(
        align="right",
        dx=-8,
        fontSize=16,
        fontWeight="bold",
    ).encode(
        text="Label:N",
        color=alt.condition(
            alt.datum.Treatment == "FIX",
            alt.value("#FFFFFF"),
            alt.value(INK),
        ),
    )
    return with_presentation_type(
        (bars + labels).properties(height=180)
    )


def cooperation_over_rounds_chart(fix_df, rand_df):
    """Line chart of cooperation in each round, FIX against RAND."""
    frames = []
    for treatment, frame in (("FIX", fix_df), ("RAND", rand_df)):
        by_round = (
            frame.assign(cooperated=frame["action_player"] == "C")
            .groupby("round")["cooperated"]
            .mean()
            .mul(100)
            .rename("Rate")
            .reset_index()
        )
        by_round["Treatment"] = treatment
        frames.append(by_round)

    data = pd.concat(frames, ignore_index=True)
    return with_presentation_type(
        alt.Chart(data)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X(
                "round:Q",
                title="Round",
                axis=alt.Axis(
                    labelFontSize=16,
                    titleFontSize=17,
                    values=list(range(0, 101, 10)),
                ),
            ),
            y=alt.Y(
                "Rate:Q",
                title="Cooperation rate (%)",
                scale=alt.Scale(domain=[0, 100]),
                axis=alt.Axis(labelFontSize=16, titleFontSize=17),
            ),
            color=treatment_color(),
            tooltip=[
                alt.Tooltip("Treatment:N"),
                alt.Tooltip("round:Q", title="Round"),
                alt.Tooltip("Rate:Q", title="Cooperation rate", format=".1f"),
            ],
        )
        .properties(height=380)
    )


def response_comparison_chart(response_data):
    """Grouped bars for cooperation after the opponent's previous action."""
    long = response_data.melt(
        id_vars="Previous Opponent Action",
        value_vars=["FIX", "RAND"],
        var_name="Treatment",
        value_name="Rate",
    )
    long["Label"] = long["Rate"].map(lambda value: f"{value:.2f}%")
    base = alt.Chart(long).encode(
        x=alt.X(
            "Rate:Q",
            title="Cooperation rate (%)",
            scale=alt.Scale(domain=[0, 90]),
            axis=alt.Axis(
                values=list(range(0, 91, 10)),
                labelFontSize=16,
                titleFontSize=17,
            ),
        ),
        y=alt.Y(
            "Previous Opponent Action:N",
            sort=["Cooperation", "Defection"],
            title=None,
            axis=alt.Axis(labelFontSize=16),
        ),
        yOffset="Treatment:N",
    )
    bars = base.mark_bar(cornerRadiusEnd=3).encode(
        color=treatment_color(),
        tooltip=[
            alt.Tooltip("Previous Opponent Action:N", title="Previous action"),
            alt.Tooltip("Treatment:N"),
            alt.Tooltip("Label:N", title="Cooperation rate"),
        ],
    )
    labels = base.mark_text(
        align="right",
        dx=-8,
        fontSize=16,
        fontWeight="bold",
    ).encode(
        text="Label:N",
        color=alt.condition(
            alt.datum.Treatment == "FIX",
            alt.value("#FFFFFF"),
            alt.value(INK),
        ),
    )
    return with_presentation_type(
        (bars + labels).properties(height=280)
    )


def _chart_axis():
    """Shared axis type for the presentation charts."""
    return alt.Axis(labelFontSize=16, titleFontSize=17, labelAngle=0)


def styled_line(frame, x, y, x_title, y_title):
    """Single purple line with black axis labels."""
    return with_presentation_type(
        alt.Chart(frame)
        .mark_line(
            color=PURPLE,
            strokeWidth=2.5,
            point=alt.OverlayMarkDef(color=PURPLE, filled=True, size=70),
        )
        .encode(
            x=alt.X(f"{x}:Q", title=x_title, axis=_chart_axis()),
            y=alt.Y(f"{y}:Q", title=y_title, axis=_chart_axis()),
            tooltip=[
                alt.Tooltip(f"{x}:Q", title=x_title, format=".2f"),
                alt.Tooltip(f"{y}:Q", title=y_title, format=".2f"),
            ],
        )
        .properties(height=320)
    )


def styled_value_bars(frame, x, y, x_title, y_title, color=PURPLE):
    """Vertical bars in one presentation color."""
    order = frame.sort_values(x)[x].tolist()
    return with_presentation_type(
        alt.Chart(frame)
        .mark_bar(
            color=color,
            cornerRadiusTopLeft=3,
            cornerRadiusTopRight=3,
        )
        .encode(
            x=alt.X(
                f"{x}:O",
                sort=order,
                title=x_title,
                axis=_chart_axis(),
            ),
            y=alt.Y(f"{y}:Q", title=y_title, axis=_chart_axis()),
            tooltip=[
                alt.Tooltip(f"{x}:O", title=x_title),
                alt.Tooltip(f"{y}:Q", title=y_title, format=".2f"),
            ],
        )
        .properties(height=320)
    )


def styled_scenario_bars(frame, y, y_title):
    """Control in purple and Reputation Trap in orange."""
    return with_presentation_type(
        alt.Chart(frame)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(
                "scenario:N",
                sort=["Control", "Reputation Trap"],
                title=None,
                axis=_chart_axis(),
            ),
            y=alt.Y(f"{y}:Q", title=y_title, axis=_chart_axis()),
            color=alt.Color(
                "scenario:N",
                title=None,
                scale=alt.Scale(
                    domain=["Control", "Reputation Trap"],
                    range=[PURPLE, ORANGE],
                ),
                legend=alt.Legend(
                    orient="bottom",
                    labelFontSize=18,
                    labelFontWeight="bold",
                ),
            ),
            tooltip=[
                alt.Tooltip("scenario:N", title="Scenario"),
                alt.Tooltip(f"{y}:Q", title=y_title, format=".2f"),
            ],
        )
        .properties(height=320)
    )


def styled_influence_scatter(frame):
    """Individual runs colored from purple to orange by social influence."""
    return with_presentation_type(
        alt.Chart(frame)
        .mark_circle(size=80, opacity=0.75)
        .encode(
            x=alt.X(
                "social_influence:Q",
                title="Social influence",
                axis=_chart_axis(),
            ),
            y=alt.Y(
                "cooperation_rate:Q",
                title="Cooperation rate",
                axis=_chart_axis(),
            ),
            color=alt.Color(
                "social_influence:Q",
                title="Social influence",
                scale=alt.Scale(range=[PURPLE, ORANGE]),
                legend=alt.Legend(
                    orient="bottom",
                    labelFontSize=16,
                    titleFontSize=16,
                ),
            ),
            tooltip=[
                alt.Tooltip("simulation:Q", title="Run"),
                alt.Tooltip("social_influence:Q", title="Social influence", format=".2f"),
                alt.Tooltip("cooperation_rate:Q", title="Cooperation rate", format=".2f"),
            ],
        )
        .properties(height=360)
    )


def styled_trust_scatter(frame):
    """Trust in each run, Control in purple and Reputation Trap in orange."""
    return with_presentation_type(
        alt.Chart(frame)
        .mark_circle(size=80, opacity=0.8)
        .encode(
            x=alt.X(
                "simulation_id:Q",
                title="Simulation",
                axis=alt.Axis(
                    values=list(range(0, 31, 5)),
                    labelFontSize=16,
                    titleFontSize=17,
                ),
            ),
            y=alt.Y(
                "average_trust_in_target:Q",
                title="Average trust in target",
                axis=_chart_axis(),
            ),
            color=alt.Color(
                "scenario:N",
                title=None,
                scale=alt.Scale(
                    domain=["Control", "Reputation Trap"],
                    range=[PURPLE, ORANGE],
                ),
                legend=alt.Legend(
                    orient="bottom",
                    labelFontSize=18,
                    labelFontWeight="bold",
                ),
            ),
            tooltip=[
                alt.Tooltip("simulation_id:Q", title="Simulation"),
                alt.Tooltip("scenario:N", title="Scenario"),
                alt.Tooltip(
                    "average_trust_in_target:Q",
                    title="Average trust",
                    format=".2f",
                ),
            ],
        )
        .properties(height=360)
    )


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
        # 1.1. MEASURES USED ON THIS PAGE
        # --------------------------------------------------

        total_ratings = len(bitcoin_df)

        unique_users = pd.unique(
            pd.concat([
                bitcoin_df["source"],
                bitcoin_df["target"]
            ])
        ).size

        positive_count = int((bitcoin_df["rating"] > 0).sum())
        negative_count = int((bitcoin_df["rating"] < 0).sum())
        positive_rate = positive_count / total_ratings * 100
        negative_rate = negative_count / total_ratings * 100

        # target = user who receives a rating, source = user who gives one.
        received_counts = bitcoin_df["target"].value_counts()
        given_counts = bitcoin_df["source"].value_counts()
        typical_received = int(received_counts.median())
        most_received = int(received_counts.iloc[0])

        user_activity = pd.concat([
            bitcoin_df.groupby("source").size().rename("out_degree"),
            bitcoin_df.groupby("target").size().rename("in_degree")
        ], axis=1).fillna(0)

        mean_rating = (
            bitcoin_df.groupby("target")["rating"]
            .mean()
            .rename("mean_rating")
        )
        user_positive_rate = (
            bitcoin_df.assign(
                is_positive=(bitcoin_df["rating"] > 0).astype(int)
            )
            .groupby("target")["is_positive"]
            .mean()
            .rename("positive_rate")
        )

        user_metrics = (
            user_activity
            .join(mean_rating, how="left")
            .join(user_positive_rate, how="left")
        )
        user_metrics["total_degree"] = (
            user_metrics["in_degree"] + user_metrics["out_degree"]
        )

        correlation_matrix = user_metrics[
            ["in_degree", "out_degree", "mean_rating", "positive_rate"]
        ].corr(method="spearman")

        activity_reputation_corr = user_metrics[
            ["total_degree", "mean_rating"]
        ].corr(method="spearman").iloc[0, 1]
        visibility_positive_corr = correlation_matrix.loc[
            "in_degree", "positive_rate"
        ]
        exchange_corr = correlation_matrix.loc["in_degree", "out_degree"]
        rating_positive_corr = correlation_matrix.loc[
            "mean_rating", "positive_rate"
        ]

        positive_label = f"Positive ({positive_rate:.2f}%)"
        negative_label = f"Negative ({negative_rate:.2f}%)"
        rating_counts = pd.DataFrame({
            "Rating": [positive_label, negative_label],
            "Count": [positive_count, negative_count],
        })
        rating_counts["Share"] = (
            rating_counts["Count"] / rating_counts["Count"].sum()
        )

        # A square view keeps the arc circular on a wide slide.
        rating_donut = (
            alt.Chart(rating_counts)
            .mark_arc(innerRadius=72, outerRadius=118)
            .encode(
                theta=alt.Theta("Count:Q", stack=True),
                color=alt.Color(
                    "Rating:N",
                    title=None,
                    scale=alt.Scale(
                        domain=[positive_label, negative_label],
                        range=[PURPLE, ORANGE],
                    ),
                    legend=alt.Legend(
                        orient="bottom",
                        labelFontSize=18,
                        labelFontWeight="bold",
                        labelLimit=0,
                        direction="horizontal",
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Rating:N"),
                    alt.Tooltip("Count:Q", format=","),
                    alt.Tooltip("Share:Q", format=".2%"),
                ],
            )
            .properties(width=520, height=320)
        )
        rating_donut = with_presentation_type(rating_donut)

        # --------------------------------------------------
        # 1.2. PAGE
        # --------------------------------------------------

        st.markdown(
            """
            <style>
            .st-key-bitcoin_page .kicker {
                margin: 0 0 0.15rem 0;
                font-size: 0.78rem;
                font-weight: 700;
                letter-spacing: 0.16em;
                text-transform: uppercase;
                color: #9B59B6;
            }
            .st-key-bitcoin_page [data-testid="stMetricValue"] {
                font-variant-numeric: tabular-nums;
            }
            .st-key-bitcoin_page .chart-note {
                margin: 0.1rem 0 0.45rem 0;
                font-size: 1.35rem;
                font-weight: 700;
                line-height: 1.3;
                color: #000000;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="bitcoin_page"):

            st.markdown(
                '<p class="kicker">Real-world trust</p>',
                unsafe_allow_html=True,
            )
            st.header("Bitcoin OTC Trust Network")
            st.markdown(
                "On a marketplace where users rate one another from "
                "**−10 to +10**, trust is the default: "
                f"**{positive_rate:.0f}% of ratings are positive.**"
            )
            st.caption(
                "Stanford SNAP  ·  November 2010 – January 2016  ·  "
                "These are user-assigned ratings, not observed behavior."
            )

            ratings_col, people_col, positive_col, negative_col = st.columns(4)
            ratings_col.metric(
                "Ratings",
                f"{total_ratings:,}",
                border=True,
                help="Directed ratings from one user to another.",
            )
            people_col.metric(
                "People",
                f"{unique_users:,}",
                border=True,
                help="Users who gave or received at least one rating.",
            )
            positive_col.metric(
                "Positive",
                f"{positive_rate:.2f}%",
                border=True,
                help="Share of ratings above zero.",
            )
            negative_col.metric(
                "Negative",
                f"{negative_rate:.2f}%",
                border=True,
                help="Share of ratings below zero.",
            )

            st.space("large")

            # Trust is common, but not universal.
            st.subheader("Trust is the default")
            chart_col, story_col = st.columns(
                [1.05, 1],
                gap="large",
                vertical_alignment="center",
            )
            with chart_col:
                with st.container(
                    horizontal=True,
                    horizontal_alignment="center",
                ):
                    st.altair_chart(rating_donut, width="content", theme=None)
            with story_col:
                with st.container(border=True):
                    st.markdown("**The point**")
                    st.markdown(
                        f"**{positive_count:,}** ratings signal trust.  \n"
                        f"**{negative_count:,}** ratings signal distrust."
                    )
                    st.write(
                        "Negative ratings are uncommon, not missing. "
                        "They are the exception inside a network that "
                        "mostly chooses to trust."
                    )

            st.space("large")

            # A few accounts collect most of the ratings.
            st.subheader("Attention is concentrated")
            st.markdown(
                f"The typical person is rated **{typical_received}** times. "
                f"The most visible person is rated **{most_received:,}** times."
            )

            received_col, given_col = st.columns(2, gap="large")
            with received_col:
                st.markdown("**Most rated**")
                st.markdown(
                    '<p class="chart-note">Ratings received · top 10 users</p>',
                    unsafe_allow_html=True,
                )
                st.altair_chart(
                    rank_bar_chart(received_counts.head(10), PURPLE, x_step=40),
                    width="stretch",
                    theme=None,
                )
            with given_col:
                st.markdown("**Most active**")
                st.markdown(
                    '<p class="chart-note">Ratings given · top 10 users</p>',
                    unsafe_allow_html=True,
                )
                st.altair_chart(
                    rank_bar_chart(given_counts.head(10), ORANGE),
                    width="stretch",
                    theme=None,
                )

            st.space("large")

            # Activity and reputation are not the same thing.
            st.subheader("Visibility is not reputation")
            st.markdown(
                "Spearman correlation across users. "
                "Closer to **+1** or **−1** means a stronger ranked relationship. "
                "Closer to **0** means little relationship. "
                "Correlation is not causation."
            )

            matrix_col, reading_col = st.columns(
                [1.15, 0.85],
                gap="large",
                vertical_alignment="center",
            )
            with matrix_col:
                st.altair_chart(
                    correlation_heatmap(correlation_matrix),
                    width="stretch",
                    theme=None,
                )
                st.caption(
                    "Received = ratings a user got. "
                    "Given = ratings a user made. "
                    "Purple is a positive relationship. "
                    "Orange is a negative one."
                )
            with reading_col:
                st.metric(
                    "Given ↔ received",
                    f"{exchange_corr:+.2f}",
                    border=True,
                    help="People who rate others a lot also tend to be rated a lot.",
                )
                st.metric(
                    "Activity ↔ average rating",
                    f"{activity_reputation_corr:+.2f}",
                    border=True,
                    help="Total ratings given and received versus the average rating received.",
                )
                st.metric(
                    "Received ↔ share positive",
                    f"{visibility_positive_corr:+.2f}",
                    border=True,
                    help="Users who receive more ratings have a lower share of positive ratings.",
                )
                st.caption(
                    f"Average rating and the share of positive ratings "
                    f"move together ({rating_positive_corr:+.2f}). "
                    "That link is expected: both describe the same ratings."
                )

            st.space("large")

            # Closing line a presenter can read without scrolling through charts.
            st.subheader("Three things to remember")
            takeaway_1, takeaway_2, takeaway_3 = st.columns(3, gap="medium")
            with takeaway_1:
                with st.container(border=True):
                    st.markdown("**1 · Trust is the norm**")
                    st.write(
                        f"{positive_rate:.2f}% of ratings are positive. "
                        f"{negative_rate:.2f}% are negative."
                    )
            with takeaway_2:
                with st.container(border=True):
                    st.markdown("**2 · Attention is uneven**")
                    st.write(
                        f"Most people are rated about {typical_received} times. "
                        f"One person is rated {most_received:,} times."
                    )
            with takeaway_3:
                with st.container(border=True):
                    st.markdown("**3 · Busy is not trusted**")
                    st.write(
                        "A more visible user does not earn a higher "
                        f"share of positive ratings ({visibility_positive_corr:+.2f})."
                    )

            with st.container(border=True):
                st.markdown("**What this does not show**")
                st.write(
                    "Bitcoin OTC ratings are opinions users wrote about each other. "
                    "They are not direct observations of cooperation, honesty, or fraud, "
                    "so they are not proof that someone is trustworthy."
                )

            st.space("small")

            with st.expander("How Spearman correlation is calculated"):
                st.latex(r"\rho = 1 - \frac{6\sum d_i^2}{n(n^2-1)}")
                st.write(
                    "Spearman correlation compares the ranks of two measures, "
                    "not their raw values. dᵢ is the difference between the two "
                    "ranks for user i, and n is the number of users. "
                    "This simplified formula assumes there are no tied ranks."
                )

            with st.expander("Look at the processed data"):
                st.dataframe(bitcoin_df.head(10), width="stretch")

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

        st.altair_chart(
            cooperation_comparison_chart(fix_cooperation, rand_cooperation),
            width="stretch",
            theme=None,
        )

        st.divider()

        # --------------------------------------------------
        # 2.3. COOPERATION OVER ROUNDS
        # --------------------------------------------------

        st.subheader("Cooperation Over Rounds")

        st.altair_chart(
            cooperation_over_rounds_chart(fix_df, rand_df),
            width="stretch",
            theme=None,
        )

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
        st.altair_chart(
            response_comparison_chart(response_data),
            width="stretch",
            theme=None,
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

        st.altair_chart(
            styled_line(
                exp1_df,
                "initial_cooperation_rate",
                "final_cooperation_rate",
                "Initial cooperation rate",
                "Final cooperation rate",
            ),
            width="stretch",
            theme=None,
        )

        # Display defection rates and average scores separately.
        col1, col2 = st.columns(2)

        with col1:
            st.write("Final Defection Rate")
            st.altair_chart(
                styled_value_bars(
                    exp1_df,
                    "initial_cooperation_rate",
                    "defection_rate",
                    "Initial cooperation rate",
                    "Defection rate",
                    color=ORANGE,
                ),
                width="stretch",
                theme=None,
            )

        with col2:
            st.write("Average Agent Score")
            st.altair_chart(
                styled_value_bars(
                    exp1_df,
                    "initial_cooperation_rate",
                    "average_score",
                    "Initial cooperation rate",
                    "Average score",
                ),
                width="stretch",
                theme=None,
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

        st.altair_chart(
            styled_line(
                exp2_df,
                "memory_depth",
                "cooperation_rate",
                "Memory depth",
                "Cooperation rate",
            ),
            width="stretch",
            theme=None,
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

        st.altair_chart(
            styled_line(
                exp3_df,
                "reputation_influence",
                "cooperation_rate",
                "Reputation influence",
                "Cooperation rate",
            ),
            width="stretch",
            theme=None,
        )

        # Display defection rates and average scores.
        col1, col2 = st.columns(2)

        with col1:
            st.write("Defection Rate")
            st.altair_chart(
                styled_value_bars(
                    exp3_df,
                    "reputation_influence",
                    "defection_rate",
                    "Reputation influence",
                    "Defection rate",
                    color=ORANGE,
                ),
                width="stretch",
                theme=None,
            )

        with col2:
            st.write("Average Agent Score")
            st.altair_chart(
                styled_value_bars(
                    exp3_df,
                    "reputation_influence",
                    "average_score",
                    "Reputation influence",
                    "Average score",
                ),
                width="stretch",
                theme=None,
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

        st.altair_chart(
            styled_line(
                exp4_df,
                "social_influence",
                "cooperation_mean",
                "Social influence",
                "Average cooperation",
            ),
            width="stretch",
            theme=None,
        )

        # Display mean cooperation and its standard deviation.
        st.write("Summary of 30 Simulation Runs")
        st.dataframe(exp4_df)

        # Use individual simulation runs to inspect variation.
        st.subheader("Cooperation Across Individual Runs")

        st.altair_chart(
            styled_influence_scatter(exp4_runs),
            width="stretch",
            theme=None,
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
            st.altair_chart(
                styled_scenario_bars(
                    exp5_df,
                    "target_selections_mean",
                    "Average target interactions",
                ),
                width="stretch",
                theme=None,
            )

        with col2:
            st.write("Average Trust in Target")
            st.altair_chart(
                styled_scenario_bars(
                    exp5_df,
                    "average_trust_mean",
                    "Average trust in target",
                ),
                width="stretch",
                theme=None,
            )

        # Compare cooperation in both scenarios.
        st.subheader("Cooperation Rate by Scenario")

        st.altair_chart(
            styled_scenario_bars(
                exp5_df,
                "cooperation_mean",
                "Cooperation rate",
            ),
            width="stretch",
            theme=None,
        )

        # Inspect variation across individual simulation runs.
        st.subheader("Trust Across Individual Simulation Runs")

        st.altair_chart(
            styled_trust_scatter(exp5_runs),
            width="stretch",
            theme=None,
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

