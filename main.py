import argparse
import uuid
from workflow import create_workflow
from database import init_db

def main():
    parser = argparse.ArgumentParser(description="Cold Emailing System CLI")
    parser.add_argument("file_path", help="Path to the Excel campaign file")
    parser.add_argument("--thread_id", default=str(uuid.uuid4()), help="Thread ID for persistence")

    args = parser.parse_args()

    # Initialize DB if needed
    try:
        init_db()
    except Exception as e:
        print(f"Warning: Database initialization failed: {e}")

    print(f"Starting Campaign with file: {args.file_path}")
    print(f"Thread ID: {args.thread_id}")

    app = create_workflow()

    initial_state = {"file_path": args.file_path}
    config = {"configurable": {"thread_id": args.thread_id}}

    try:
        # Run the graph
        for output in app.stream(initial_state, config=config):
            for key, value in output.items():
                print(f"Finished Node: {key}")
                if key == "dispatcher":
                    idx = value.get("current_lead_index")
                    print(f"Processed lead index: {idx}")

        print("Campaign processing completed.")

    except Exception as e:
        print(f"Error executing workflow: {e}")

if __name__ == "__main__":
    main()
