from typing import Dict, Any
from utils import get_tavily_client

def conduct_research(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Conducts deep research on the current lead using Tavily.
    """
    leads = state.get("leads", [])
    current_index = state.get("current_lead_index", 0)

    if current_index >= len(leads):
        return {}

    lead = leads[current_index]
    email = lead.get("email")

    tavily_client = get_tavily_client()
    research_context = ""

    if not tavily_client:
        print(f"API keys missing, running in MOCK mode for Researcher on {email}.")
        research_context = f"Mock research for {lead.get('first_name')} at {lead.get('company')}. Recent news: Company raised Series B. Launched new AI product."
    else:
        query = f"Recent news and updates for {lead.get('company')} and {lead.get('first_name')} {lead.get('last_name')}"
        try:
            response = tavily_client.search(query=query, search_depth="advanced", max_results=3)
            research_context = str(response)
        except Exception as e:
            print(f"Error researching {email}: {e}")
            research_context = f"Research failed: {e}"

    # Update state
    research_data = state.get("research_data", {}).copy()
    research_data[email] = research_context

    return {"research_data": research_data}
