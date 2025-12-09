
import os
import logging
from typing import Dict, Any, List
from threading import Lock
from dotenv import load_dotenv, find_dotenv

# LangChain Core
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory

# Existing Engines
from .financial_calculator import get_calculator_agent
from .analyst import AnalystAgent

# New Skills
from LP_Agent.agents.skills.financial_modeling import FinancialModeling
from LP_Agent.agents.skills.sql_reviewer import SQLReviewer

# Logging
logger = logging.getLogger(__name__)
load_dotenv(find_dotenv())

class V5Orchestrator:
    """
    V5 Architecture: The Orchestrator Agent.
    - Replaces the "Router Switch" with a Reasoning Agent.
    - Maintains Conversation Memory (Context).
    - Calls Tools: `MathTool`, `AnalystTool`, `FinancialModeler`, `SQLOptimizer`.
    """
    
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        
        # 1. Initialize Sub-Engines
        self.math_engine = get_calculator_agent()
        self.analyst_engine = AnalystAgent(data_dir=root_dir)
        self.financial_modeler = FinancialModeling()
        self.sql_reviewer = SQLReviewer()
        
        # 2. Define Tools
        self.tools = [
            StructuredTool.from_function(
                func=self._call_math_engine,
                name="FundMetricsCalculator",
                description="Calculates Fund-level metrics (NAV, TVPI, DPI, IRR, Capital Calls). Input: A concise request like 'TVPI for Nazca III'."
            ),
            StructuredTool.from_function(
                func=self._call_analyst_engine,
                name="PortfolioAnalyst",
                description="Analyzes Portfolio Data: Companies, Sectors, Ownership %, Investment Amounts, and Lists. Input: A clear question like 'List Fintech companies' or 'Ownership in Yuno'."
            ),
            StructuredTool.from_function(
                func=self._run_dcf_model,
                name="ValuationModeler",
                description="Runs complex valuation models (DCF, Sensitivity). Use when user asks for 'Valuation of [Company]', 'DCF', or 'What if growth changes?'."
            ),
            StructuredTool.from_function(
                func=self._optimize_sql,
                name="SQLQueryOptimizer",
                description="Analyzes and optimizes SQL queries. Use ONLY if you are asked to write/debug SQL or plan a database query."
            )
        ]
        
        # 3. Create Agent Definition (Prompt + LLM)
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
        self.prompt = self._create_prompt()
        self.agent_definition = create_openai_tools_agent(self.llm, self.tools, self.prompt)
        
        # 4. Memory Store (Session ID -> History)
        self.memory_store = {}
        
        logger.info("✓ V5 Orchestrator Initialized (Skills: Math, Analyst, Valuation, SQL)")

    def _call_math_engine(self, query: str) -> str:
        """Wrapper for Math Agent"""
        return self.math_engine.process_query(query)

    def _call_analyst_engine(self, query: str) -> str:
        """Wrapper for Analyst Agent"""
        return self.analyst_engine.process_query(query)

    def _run_dcf_model(self, company: str, initial_fcf: float = 100, growth_rate: float = 0.2, years: int = 5) -> str:
        """Wrapper for FinancialModeling DCF"""
        # Note: In a real scenario, we would fetch FCF from the Analyst DB. 
        # Here we use defaults or user inputs to demonstrate the skill.
        try:
            growth_rates = [growth_rate] * years
            result = self.financial_modeler.generate_dcf_projections(
                initial_fcf=initial_fcf,
                growth_rates=growth_rates,
                wacc=0.10,
                terminal_growth_rate=0.03
            )
            return f"DCF Result for {company}:\n{result}"
        except Exception as e:
            return f"Error running DCF: {str(e)}"

    def _optimize_sql(self, query: str) -> str:
        """Wrapper for SQLReviewer"""
        try:
            result = self.sql_reviewer.review_query(query)
            if result['is_optimized']:
                return "SQL is optimized."
            else:
                return f"SQL Issues Found: {result['warnings']} -> Suggestions: {result['suggestions']}"
        except Exception as e:
            return f"Error reviewing SQL: {str(e)}"

    def _create_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_messages([
            ("system", """You are the Chief of Staff for Nazca Ventures' LP Relations.
Your goal is to answer Limited Partner (LP) questions accurately by coordinating with your specialized teams.

### YOUR TEAMS (TOOLS):
1. **FundMetricsCalculator**:
   - Use for HIGH-LEVEL Fund performance: NAV, TVPI, DPI, IRR, RVPI.
   - Use for Capital Calls, Distributions, and Fees.
   
2. **PortfolioAnalyst**:
   - Use for COMPANY-LEVEL details: Specific companies (Yuno, Albo), Sectors (Fintech), Ownership %, Investment Allocations.
   - Use for Lists of companies or "Breakdowns".

3. **ValuationModeler**:
   - Use ONLY for advanced valuation questions (DCF, Scenarios).
   - Example: "Run a DCF for Yuno assuming 20% growth" or "What is the valuation?"

4. **SQLQueryOptimizer**:
   - Use ONLY if the user specifically asks to check/debug a SQL query.

### GUIDELINES:
- **Context Matters**: If the user asks "How much is that?" or "What is our position?", look at the Chat History to know which company they are talking about.
- **Pass Full Context**: When calling a tool, make sure the query is complete. 
  - Bad: `PortfolioAnalyst("What is the position?")`
  - Good: `PortfolioAnalyst("What is the position in Yuno?")` (Derived from history)
- **Reasoning**: Always explain the numbers returned by the tools. Add context (e.g., "TVPI > 1x is good").
- **Fallbacks**: If a tool fails, apologize and try to explain why (e.g., "Data not available").

Answer the user's question based on the tool outputs."""),
            
            MessagesPlaceholder(variable_name="chat_history"),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

    def _get_executor_for_session(self, session_id: str) -> AgentExecutor:
        """Get or Create an AgentExecutor with isolated memory for this session"""
        
        if session_id not in self.memory_store:
            self.memory_store[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
            
        return AgentExecutor(
            agent=self.agent_definition,
            tools=self.tools,
            memory=self.memory_store[session_id],
            verbose=True,
            max_iterations=3,
            handle_parsing_errors=True
        )

    def process_query(self, user_question: str, session_id: str = "default") -> Dict[str, Any]:
        """Main Entry Point with Session Support"""
        result = {'success': False, 'route': 'ORCHESTRATOR', 'data': None, 'answer': None}
        
        try:
            # Get isolated executor
            executor = self._get_executor_for_session(session_id)
            
            # Invoke
            response = executor.invoke({"input": user_question})
            
            # Extract final answer
            final_answer = response.get("output", "I could not generate an answer.")
            
            result['answer'] = final_answer
            result['success'] = True
            result['data'] = "Processed by V5 Orchestrator"
            
            return result
            
        except Exception as e:
            logger.error(f"V5 Orchestrator Error: {e}")
            result['error'] = str(e)
            result['answer'] = f"I encountered an error processing your request: {str(e)}"
            return result

# Singleton
_v5_orchestrator = None
_lock = Lock()

def get_v5_workflow(root_dir: str = None) -> V5Orchestrator:
    global _v5_orchestrator
    if _v5_orchestrator is None:
        with _lock:
            if _v5_orchestrator is None:
                if root_dir is None:
                    root_dir = os.getcwd()
                _v5_orchestrator = V5Orchestrator(root_dir)
    return _v5_orchestrator
