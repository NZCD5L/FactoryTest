# Dependencies Map (Dec 2025)

## 📌 Root Directory
| File | Status | Description |
| :--- | :--- | :--- |
| `LP_Agent/` | **Active** | Core logic package. |
| `UpdatedPlanDec05/` | **Active** | Current workflow definitions. |
| `NotionTest/` | **Active** | Raw data storage (CSVs). |
| `.env.production` | **Critical** | Credentials for AWS/DB. |
| `readytoerase/` | **Pending Delete** | All cleaned junk files. |

## 📦 Package: `LP_Agent`
| File | Status | Description |
| :--- | :--- | :--- |
| `agents/lp_agent/` | **Active** | The renamed package (formerly `lp_agent Created`). |
| `agents/lp_agent/financial_calculator.py` | **Core** | Shared by V5 & Two-Agent. |
| `agents/lp_agent/v5_orchestrator.py` | **Core** | V5 Entry point. |
| `shared/` | **Active** | Data access utilities. |
| `api.py` | **Active** | API Endpoint. |

## 🔄 Workflow Dependencies
*   `UpdatedPlanDec05/two_agent_workflow.py` **REQUIRES** `LP_Agent/agents/lp_agent/financial_calculator.py`.
*   `UpdatedPlanDec05/extract_metadata.py` **WRITES TO** `LP_Agent/companies_metadata.csv`.
*   `LP_Agent/shared/analytics/data_loader.py` **READS FROM** `LP_Agent/entrena_lupe/` and `LP_Agent/datos_lupe_limpio/`.

## 🗑️ Cleanup Status
*   **Moved to `readytoerase`**: Old test scripts, duplicate PDRs, logs, temp deployment scripts.
*   **Action**: Review `readytoerase` and delete when confident.
