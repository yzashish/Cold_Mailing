import pandas as pd
from typing import Dict, Any
from models import Lead, CampaignParameters, CampaignState
from langchain_core.messages import HumanMessage

def ingest_campaign_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Reads campaign parameters and leads from an Excel file.
    Expected state input: {'file_path': 'path/to/file.xlsx'}
    """
    file_path = state.get("file_path")
    if not file_path:
        # Check if already ingested?
        if state.get("leads"):
             return {}
        raise ValueError("File path not provided in state.")

    try:
        # Read Parameters Sheet
        xls = pd.ExcelFile(file_path, engine='openpyxl')

        # Parse Parameters
        if 'Parameters' not in xls.sheet_names:
            raise ValueError("Sheet 'Parameters' not found in Excel file.")

        df_params = pd.read_excel(xls, sheet_name='Parameters')
        params_dict = dict(zip(df_params['Parameter'], df_params['Value']))

        campaign_params = CampaignParameters(**params_dict)

        # Parse Leads
        if 'Leads' not in xls.sheet_names:
            raise ValueError("Sheet 'Leads' not found in Excel file.")

        df_leads = pd.read_excel(xls, sheet_name='Leads')

        leads = []
        for _, row in df_leads.iterrows():
            lead_data = row.to_dict()
            lead_data = {k: v for k, v in lead_data.items() if pd.notna(v)}
            lead = Lead(**lead_data)
            leads.append(lead.model_dump())

        return {
            "parameters": campaign_params.model_dump(),
            "leads": leads,
            "current_lead_index": 0,
            "research_data": {},
            "email_drafts": {},
            "processing_completed": False
        }

    except Exception as e:
        print(f"Error ingest_campaign_data: {e}")
        raise e
