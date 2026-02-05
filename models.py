from pydantic import BaseModel, Field, EmailStr
from typing import List, Dict, Optional, Any
from typing_extensions import TypedDict

class Lead(BaseModel):
    """Represents a potential lead."""
    first_name: str
    last_name: str
    email: EmailStr
    company: str
    role: str
    linkedin_url: Optional[str] = None
    extra_info: Optional[str] = None

class CampaignParameters(BaseModel):
    """Parameters for the email campaign."""
    campaign_topic: str = Field(description="The main topic or product of the campaign")
    tone: str = Field(default="professional", description="The desired tone of the email")
    max_leads: int = Field(default=10, description="Maximum number of leads to process")
    target_criteria: str = Field(description="Description of the target audience for prospecting")
    sender_identity: str = Field(description="Name and role of the sender")

class CampaignState(TypedDict):
    """State for the LangGraph workflow."""
    file_path: Optional[str] # Input file path
    parameters: Dict[str, Any] # Serialized CampaignParameters
    leads: List[Dict[str, Any]] # List of serialized Lead objects
    current_lead_index: int
    research_data: Dict[str, Any] # Key: Lead Email, Value: Research Data
    email_drafts: Dict[str, str] # Key: Lead Email, Value: Draft Body
    processing_completed: bool
