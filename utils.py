import os
from tavily import TavilyClient
from langchain_groq import ChatGroq

def get_tavily_client():
    api_key = os.environ.get("TAVILY_API_KEY")
    if api_key:
        return TavilyClient(api_key=api_key)
    return None

def get_groq_client():
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key:
        return ChatGroq(temperature=0, model_name="llama3-70b-8192", groq_api_key=api_key)
    return None
