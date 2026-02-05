from typing import Dict, Any
from database import log_email
import yagmail
import os

def dispatch_email(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sends the email and logs it to the database.
    """
    leads = state.get("leads", [])
    current_index = state.get("current_lead_index", 0)

    if current_index >= len(leads):
        return {"processing_completed": True}

    lead = leads[current_index]
    email = lead.get("email")
    draft = state.get("email_drafts", {}).get(email)
    research = state.get("research_data", {}).get(email, "")

    if not draft:
        print(f"No draft found for {email}, skipping.")
        return {"current_lead_index": current_index + 1}

    # Sending logic
    status = "SENT"
    gmail_user = os.environ.get("GMAIL_USER")
    gmail_password = os.environ.get("GMAIL_PASSWORD")

    if gmail_user and gmail_password:
        try:
            yag = yagmail.SMTP(user=gmail_user, password=gmail_password)
            subject = "Cold Outreach"
            body = draft
            if "Subject:" in draft:
                parts = draft.split("\n", 1)
                subject = parts[0].replace("Subject:", "").strip()
                body = parts[1].strip()

            yag.send(to=email, subject=subject, contents=body)
            print(f"Email sent to {email} via Yagmail.")
        except Exception as e:
            print(f"Failed to send email to {email}: {e}")
            status = f"FAILED: {e}"
    else:
        print(f"Mock Sending Email to {email}:")
        print("-" * 20)
        print(draft)
        print("-" * 20)

    # Log to DB
    log_email(
        lead_email=email,
        lead_name=f"{lead.get('first_name')} {lead.get('last_name')}",
        research_context=research,
        email_body=draft,
        status=status
    )

    # Increment index
    next_index = current_index + 1
    completed = next_index >= len(leads)

    return {
        "current_lead_index": next_index,
        "processing_completed": completed
    }
