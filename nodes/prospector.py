import os
import json
import pandas as pd
from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from models import Lead
from utils import get_tavily_client, get_groq_client

def prospect_leads(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Identifies new leads matching target criteria.
    """
    params = state.get("parameters", {})
    criteria = params.get("target_criteria", "tech companies")
    existing_leads = state.get("leads", [])

    tavily_client = get_tavily_client()
    groq_chat = get_groq_client()

    new_leads = []

    # Mock Mode if keys missing
    if not tavily_client or not groq_chat:
        print("API keys missing, running in MOCK mode for Prospector.")
        # Generate 1 dummy lead
        new_leads.append({
            "first_name": "Mock",
            "last_name": "Lead",
            "email": "mock.lead@newcompany.com",
            "company": "New Mock Co",
            "role": "Founder",
            "extra_info": "Found via prospecting"
        })
    else:
        # Real Mode
        query = f"Find companies and key contact people matching: {criteria}. Include email if possible."
        try:
            search_result = tavily_client.search(query=query, search_depth="advanced", max_results=5)
            context = str(search_result)

            # Use Groq to extract leads
            prompt = ChatPromptTemplate.from_template(
                """
                Extract a list of leads from the following search results.
                Return ONLY a JSON array of objects with keys: first_name, last_name, email, company, role.
                If email is not found, guess it or leave placeholder "unknown".
                Search Results: {context}
                """
            )
            chain = prompt | groq_chat
            response = chain.invoke({"context": context})
            content = response.content

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1]

            parsed_leads = json.loads(content)

            # Validate and convert to Lead model format
            for l in parsed_leads:
                try:
                    lead = Lead(
                        first_name=l.get("first_name", "Unknown"),
                        last_name=l.get("last_name", "Unknown"),
                        email=l.get("email", "unknown@example.com"),
                        company=l.get("company", "Unknown"),
                        role=l.get("role", "Unknown"),
                        extra_info="Found via prospecting"
                    )
                    new_leads.append(lead.model_dump())
                except Exception as e:
                    print(f"Skipping invalid lead from LLM: {l}, error: {e}")

        except Exception as e:
            print(f"Error during prospecting: {e}")

    # Save to Output sheet (Append to Excel)
    if new_leads:
        output_file = os.path.join("data", "output_leads.xlsx")
        df_new = pd.DataFrame(new_leads)

        if os.path.exists(output_file):
             df_existing = pd.read_excel(output_file)
             df_combined = pd.concat([df_existing, df_new], ignore_index=True)
             df_combined.to_excel(output_file, index=False)
        else:
             df_new.to_excel(output_file, index=False)

        # Update State
        all_leads = existing_leads + new_leads
        return {"leads": all_leads}

    return {}
