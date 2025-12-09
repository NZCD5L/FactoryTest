# IMPROVEMENT PLAN DEC 2025

## 1. Executive Summary
This plan outlines the strategic roadmap to enhance the LP Agent's capabilities in Reasoning, Data Analysis, and Financial Modeling, followed by a Systemic Learning implementation. We prioritized **Python compatibility** and **High-Value Capabilities** for an Investor/LP use case.

## 2. Selected Strategies

### A. Reasoning Layer: SQL Planner
*   **Source:** `SQLReviewer.md`
*   **Goal:** Enable the agent to "think" about data retrieval efficiency before executing queries.
*   **Implementation:** Create `sql_planner.py` implementing "Explain & Optimize" patterns.

### B. Financial Modeling: Financial Modeling Suite (Advanced)
*   **Source:** `FinancialModeling.md`
*   **Choice:** **Financial Modeling Suite** (DCF, Monte Carlo).
*   **Reasoning:** Offers deep "What if" analysis capabilities compared to simple ratios.

### C. Data Analysis: Data Analyst (BI & Visualization)
*   **Source:** `DataScientist2.md`
*   **Choice:** **Data Analyst** (BI/Storytelling).
*   **Reasoning:** Aligns better with Investor needs (Dashboards, KPIs) than the MLOps focus of the Senior DS role.

### D. Feedback & Learning: "Interaction RAG" (Hybrid)
*   **Source:** `AgentFeedback.md` (Concepts) + `RAGImplementation.md` (Tech).
*   **Strategy:** Store validated interactions (Slack reactions) in ChromaDB to create a "Pattern Memory" for future queries.
*   **Note:** This phase starts *after* user testing of A, B, and C.

## 3. Implementation Roadmap

### Phase 1: Core Capabilities (Immediate)
1.  **SQL Planner Tool**: Implement `SQLReviewer` logic to validate/optimize queries.
2.  **Financial Tool**: Implement `FinancialModeling` logic (DCF/Sensitivity).
3.  **Orchestrator Integration**: Add new tools to `v5_orchestrator.py`.

### Phase 2: User Verification (Stop Point)
*   **Action**: Deploy Phase 1 changes.
*   **Test**: Run user tests on new Financial and SQL capabilities.
*   **Approval**: Required before proceeding to Phase 3.

### Phase 3: Systemic Feedback Loop (Future)
*   **Infrastructure**: Set up ChromaDB.
*   **Integration**: Connect Slack Events (Thumbs Up/Down) to the Vector Store.

## 4. Fallback & Recovery Plan

### Pre-Deployment Safety
1.  **Git Tagging**: Create a `pre-dec-upgrade` tag before starting.
2.  **Dependency Isolation**: All new requirements (e.g., `scipy`, `numpy_financial`) go into a separate `requirements-new.txt` first for testing.

### Runtime Safety
1.  **Feature Flags**: Wrap new tools in the Orchestrator with flags (e.g., `ENABLE_FINANCE_TOOL=True`).
    *   *Mechanism*: If a new tool fails, we can flip the env var to `False` to revert to the previous state without redeploying code.
2.  **Error Handling**: Wrap new tool executions in `try/except` blocks to return a polite "Tool Unavailable" message instead of crashing the agent.

### Restoration Procedure
If the system becomes unstable:
1.  **Disable Flags**: Set `ENABLE_SQL_PLANNER=False`, `ENABLE_FINANCE_TOOL=False`.
2.  **Rollback**: Run `git checkout pre-dec-upgrade`.
3.  **Restart**: Run `./monday_restart.sh`.
