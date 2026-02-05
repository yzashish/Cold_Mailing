from langgraph.graph import StateGraph, END
from models import CampaignState
from nodes.ingestor import ingest_campaign_data
from nodes.prospector import prospect_leads
from nodes.researcher import conduct_research
from nodes.copywriter import generate_email
from nodes.dispatcher import dispatch_email
from database import get_checkpointer

def create_workflow():
    workflow = StateGraph(CampaignState)

    # Add Nodes
    workflow.add_node("ingestor", ingest_campaign_data)
    workflow.add_node("prospector", prospect_leads)
    workflow.add_node("researcher", conduct_research)
    workflow.add_node("copywriter", generate_email)
    workflow.add_node("dispatcher", dispatch_email)

    # Set Entry Point
    workflow.set_entry_point("ingestor")

    # Add Edges
    workflow.add_edge("ingestor", "prospector")
    workflow.add_edge("prospector", "researcher")
    workflow.add_edge("researcher", "copywriter")
    workflow.add_edge("copywriter", "dispatcher")

    # Conditional Edge
    def should_continue(state):
        if state.get("processing_completed"):
            return END
        return "researcher"

    workflow.add_conditional_edges(
        "dispatcher",
        should_continue
    )

    # Compile with persistence
    checkpointer = get_checkpointer()
    app = workflow.compile(checkpointer=checkpointer)

    return app

if __name__ == "__main__":
    app = create_workflow()
    print("Workflow created successfully.")
