import unittest
import os
import shutil
import uuid
from typing import Dict, Any
from models import CampaignState, CampaignParameters
from workflow import create_workflow
from nodes.prospector import prospect_leads
from nodes.researcher import conduct_research
from nodes.copywriter import generate_email
from langgraph.checkpoint.memory import MemorySaver
import database

class TestColdEmailSystem(unittest.TestCase):

    def setUp(self):
        # Setup dummy data
        self.test_file = "data/qa_test_campaign.xlsx"
        # Ensure clean state
        if os.path.exists("data/cold_email_system.db"):
            # We might want to keep it or back it up, but for tests usually clean
            pass

    def test_1_prospecting_accuracy(self):
        print("\nTest 1: Prospecting Accuracy")
        # Direct test of prospector node
        state = {
            "parameters": {"target_criteria": "Test Criteria"},
            "leads": []
        }
        # In mock mode, it returns 1 specific lead
        result = prospect_leads(state)
        new_leads = result.get("leads", [])

        self.assertTrue(len(new_leads) > 0, "No leads returned")
        lead = new_leads[0]
        self.assertEqual(lead["company"], "New Mock Co", "Company name mismatch")
        print("PASS: Prospector returned expected mock lead.")

    def test_2_research_validity(self):
        print("\nTest 2: Research Validity")
        state = {
            "leads": [{"first_name": "Test", "last_name": "User", "email": "test@example.com", "company": "TestCo"}],
            "current_lead_index": 0,
            "research_data": {}
        }
        result = conduct_research(state)
        data = result["research_data"]["test@example.com"]
        self.assertIn("Recent news:", data, "Research data missing expected keywords")
        print("PASS: Research data contains expected mock content.")

    def test_3_tone_consistency(self):
        print("\nTest 3: Tone Consistency")
        # In mock mode, tone isn't dynamically generated, but we verify the output structure
        state = {
            "leads": [{"first_name": "Test", "last_name": "User", "email": "test@example.com", "company": "TestCo"}],
            "current_lead_index": 0,
            "research_data": {"test@example.com": "Good news"},
            "parameters": {"tone": "Friendly", "sender_identity": "Tester", "campaign_topic": "Testing"},
            "email_drafts": {}
        }
        result = generate_email(state)
        draft = result["email_drafts"]["test@example.com"]

        # Check for politeness or structure
        self.assertIn("Hi Test", draft)
        self.assertIn("Best,", draft)
        print("PASS: Email draft follows expected tone/structure.")

    def test_4_persistence(self):
        print("\nTest 4: Persistence")

        # Monkeypatch to use MemorySaver
        original_get = database.get_checkpointer
        database.get_checkpointer = lambda: MemorySaver()

        try:
            # Run workflow for one step, then resume
            app = create_workflow()
            thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": thread_id}}

            initial_state = {
                "file_path": "data/test_campaign.xlsx",
            }

            # We need to run enough to get past Ingestor
            # Stream one event
            iterator = app.stream(initial_state, config=config)

            print("Running first step...")
            first_step = next(iterator)
            print(f"First Step Output: {first_step}")
            # Should be ingestor
            self.assertIn("ingestor", first_step)

            # Check state after first step
            snapshot = app.get_state(config)
            print(f"Snapshot after step 1: {snapshot}")
            print(f"Snapshot next: {snapshot.next}")

            # Now try to resume with a new iterator (simulating crash/restart)
            print("Resuming workflow...")
            # If we pass None, it resumes.
            iterator_2 = app.stream(None, config=config)
            next_step = next(iterator_2)
            print(f"Resumed Step 1: {next_step}")

            # If LangGraph replays cached steps, we might see ingestor again
            if "ingestor" in next_step and next_step.get("__metadata__", {}).get("cached"):
                print("Observed cached ingestor step, moving to next...")
                next_step = next(iterator_2)
                print(f"Resumed Step 2: {next_step}")

            # Should be prospector
            self.assertIn("prospector", next_step)

            # Verify state passed to prospector (indirectly, by checking leads in output if possible, or just checking get_state now)
            current_state = app.get_state(config)
            print(f"Current State Values: {current_state.values}")
            self.assertIsNotNone(current_state.values.get("leads"), "State should have leads")

            print("PASS: State persisted and resumed.")

        finally:
            database.get_checkpointer = original_get

    def test_5_variable_injection(self):
        print("\nTest 5: Variable Injection")
        state = {
            "leads": [{"first_name": "VarCheck", "last_name": "User", "email": "var@example.com", "company": "VarCo"}],
            "current_lead_index": 0,
            "research_data": {"var@example.com": "Research"},
            "parameters": {"sender_identity": "Injector", "campaign_topic": "Injection", "tone": "Neutral"},
            "email_drafts": {}
        }
        result = generate_email(state)
        draft = result["email_drafts"]["var@example.com"]

        self.assertIn("Hi VarCheck", draft, "First name not injected")
        self.assertIn("VarCo", draft, "Company not injected")
        self.assertIn("Injector", draft, "Sender identity not injected")
        print("PASS: Variables correctly injected into email.")

if __name__ == "__main__":
    unittest.main()
