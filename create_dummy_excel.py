import pandas as pd
import os

data_path = os.path.join("data", "test_campaign.xlsx")

# Parameters
params_data = {
    "Parameter": ["campaign_topic", "tone", "max_leads", "target_criteria", "sender_identity"],
    "Value": ["Cloud Migration", "Helpful", 5, "CTOs of Series A startups", "Alex, Cloud Solutions Architect"]
}
df_params = pd.DataFrame(params_data)

# Leads
leads_data = {
    "first_name": ["Alice", "Bob"],
    "last_name": ["Smith", "Jones"],
    "email": ["alice@example.com", "bob@example.com"],
    "company": ["TechFlow", "DataWorks"],
    "role": ["CTO", "VP Engineering"]
}
df_leads = pd.DataFrame(leads_data)

with pd.ExcelWriter(data_path, engine='openpyxl') as writer:
    df_params.to_excel(writer, sheet_name='Parameters', index=False)
    df_leads.to_excel(writer, sheet_name='Leads', index=False)

print(f"Created {data_path}")
