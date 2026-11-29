
from society import (
    create_society,
    run_continuous_society
)


def main():

    # Create a society of 10 agents
    agents = create_society(
        total_agents=10,
        cooperation_rate=0.6
    )

    print("Starting continuous simulation...")

    # Run the simulation for 10 seconds
    results = run_continuous_society(
        agents,
        duration_seconds=10,
        reputation_influence=0,
        stream_to_kafka=True,
        interval_seconds=0.5
    )

    print("\nCONTINUOUS SIMULATION RESULTS")
    print("-----------------------------")
    print("Total events:", len(results))

    if results:
        print("\nFirst event:")
        print(results[0])

        print("\nLast event:")
        print(results[-1])


if __name__ == "__main__":
    main()
