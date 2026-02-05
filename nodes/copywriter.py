from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from utils import get_groq_client

def generate_email(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates a personalized email draft using Groq.
    """
    leads = state.get("leads", [])
    current_index = state.get("current_lead_index", 0)

    if current_index >= len(leads):
        return {}

    lead = leads[current_index]
    email = lead.get("email")
    research = state.get("research_data", {}).get(email, "No research found.")
    params = state.get("parameters", {})

    sender_identity = params.get("sender_identity", "Sales Rep")
    topic = params.get("campaign_topic", "Partnership")
    tone = params.get("tone", "Professional")

    groq_chat = get_groq_client()
    email_draft = ""

    if not groq_chat:
        print(f"API keys missing, running in MOCK mode for Copywriter on {email}.")
        email_draft = f"""Subject: Regarding {topic}

Hi {lead.get('first_name')},

I saw that {lead.get('company')} recently made headlines: {research[:50]}...
I think our solution fits well.

Best,
{sender_identity}
"""
    else:
        prompt = ChatPromptTemplate.from_template(
            """
            You are {sender_identity}. Write a cold email to {first_name} {last_name} at {company}.

            Campaign Topic: {topic}
            Tone: {tone}

            Research on the prospect:
            {research}

            The email should be personalized based on the research. Keep it concise.
            """
        )
        chain = prompt | groq_chat
        try:
            response = chain.invoke({
                "sender_identity": sender_identity,
                "first_name": lead.get("first_name"),
                "last_name": lead.get("last_name"),
                "company": lead.get("company"),
                "topic": topic,
                "tone": tone,
                "research": research
            })
            email_draft = response.content
        except Exception as e:
            print(f"Error generating email for {email}: {e}")
            email_draft = "Error generating draft."

    # Update state
    email_drafts = state.get("email_drafts", {}).copy()
    email_drafts[email] = email_draft

    return {"email_drafts": email_drafts}
