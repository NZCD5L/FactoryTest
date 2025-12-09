import sys
import os
import logging

# Add the current directory to sys.path so we can import from agents/
sys.path.append(os.getcwd())

from LP_Agent.agents.lp_agent.v5_orchestrator import get_v5_workflow

# Configure Logging
logging.basicConfig(level=logging.INFO)

def test_new_capabilities():
    print("--- Initializing V5 Orchestrator ---")
    orchestrator = get_v5_workflow(root_dir=os.getcwd() + "/LP_Agent")
    
    # 1. Test Valuation (New Skill)
    print("\n--- TEST 1: Valuation Modeler (DCF) ---")
    q1 = "Run a DCF valuation for Yuno assuming 25% growth for 5 years."
    print(f"User: {q1}")
    res1 = orchestrator.process_query(q1)
    print(f"Agent: {res1['answer']}")
    
    # 2. Test SQL Optimizer (New Skill)
    print("\n--- TEST 2: SQL Optimizer ---")
    q2 = "Check this SQL query for me: SELECT * FROM users WHERE email LIKE '%@gmail.com'"
    print(f"User: {q2}")
    res2 = orchestrator.process_query(q2)
    print(f"Agent: {res2['answer']}")
    
    # 3. Test Regression (Standard Math)
    print("\n--- TEST 3: Regression (Standard Math) ---")
    q3 = "What is the TVPI for Nazca III?"
    print(f"User: {q3}")
    res3 = orchestrator.process_query(q3)
    print(f"Agent: {res3['answer']}")

if __name__ == "__main__":
    test_new_capabilities()
