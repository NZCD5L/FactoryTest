# LP Agent - Consolidated Product Development Roadmap (Dec 2025)

**Status**: Cleaned & Consolidated ✅  
**Version**: 5.0 (Orchestrator) & Two-Agent (Router)  
**Environment**: Production (AWS EC2 / Aurora RDS)

---

## 🎯 Strategic Objective

To deliver a **unified Portfolio Analytics AI** that can handle both:
1.  **High-Speed Data Retrieval**: "What is the NAV of Nazca III?" (Handled by Two-Agent Router).
2.  **Complex Financial Modeling**: "Run a DCF for Yuno with 20% growth." (Handled by V5 Orchestrator).

We have successfully **cleaned the codebase** (Dec 12, 2025) to remove 90% of technical debt, archiving old experiments to focus on these two core workflows.

---

## 🛠️ Current Architecture (Post-Cleanup)

### 1. The "Two-Agent" Router (Live - Fast Lane)
*   **Best for**: Daily questions, simple metrics, database lookups.
*   **Mechanism**: A lightweight router classifies questions as **MATH** (Fund Metrics) or **SQL** (Portfolio Data).
*   **Status**: Active in `UpdatedPlanDec05/two_agent_workflow.py`.
*   **Data Source**: Direct SQL connection to AWS Aurora.

### 2. The V5 Orchestrator (Beta - Deep Lane)
*   **Best for**: "What if" scenarios, Valuation Modeling, heavily contextual conversations.
*   **Mechanism**: A sophisticated Agent with specialized "Skills" (Valuation, Data Science).
*   **Status**: Active in `LP_Agent/agents/lp_agent/v5_orchestrator.py`.
*   **New Skills**:
    *   **ValuationModeler**: DCF & Sensitivity Analysis.
    *   **SQLOptimizer**: For technical query improvement.

---

## 📅 Immediate Roadmap (Dec 15 - Jan 1)

### 🚩 Phase 1: Unification & Stability (Current)
*   [x] **Codebase Cleanup**: Removed 30+ hours of debugging debt by isolating production code.
*   [x] **Dependency Fix**: Renamed `lp_agent Created` -> `lp_agent` to fix import errors.
*   [ ] **Unified Entry Point**: Create a single API/Script that routes users to either the "Fast Lane" or "Deep Lane" automatically.

### 🔗 Phase 2: Production Hardening
*   [ ] **Test Coverage**: Restore unit tests for `financial_calculator.py` (now in `readytoerase/LP_Agent_tests`, needs to be brought back selectively).
*   [ ] **Environment consistency**: Ensure `.env.production` is identical across local and EC2.

### 🚀 Phase 3: Deployment
*   [ ] **Re-deploy API**: Push the cleaned `LP_Agent` to EC2.
*   [ ] **Verify Aurora Connection**: Confirm `two_agent_workflow` can query the RDS instance from the cloud.

---

## 📝 Success Metrics
*   **Debugging Time**: Reduced from hours to minutes (due to clean file structure).
*   **Accuracy**: 100% match between "Math Agent" and Excel-based reporting.
*   **Speed**: Simple SQL queries < 3 seconds.

