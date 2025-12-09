import numpy_financial as npf
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional

class FinancialModeling:
    """
    Financial Modeling Suite for Investment Analysis.
    Capabilities: DCF, Sensitivity Analysis.
    """

    def calculate_dcf(self, 
                      free_cash_flows: List[float], 
                      terminal_value: float, 
                      discount_rate: float) -> Dict[str, float]:
        """
        Calculates the Enterprise Value using Discounted Cash Flow (DCF).
        
        :param free_cash_flows: List of projected FCF for the forecast period (e.g., [100, 110, 120])
        :param terminal_value: The estimated terminal value at the end of the forecast period.
        :param discount_rate: The WACC (Weighted Average Cost of Capital) as a decimal (e.g., 0.10).
        """
        
        # Calculate PV of Cash Flows
        pv_cash_flows = 0.0
        for i, fcf in enumerate(free_cash_flows):
            # i+1 because period 1 is 1 year out
            pv_cash_flows += fcf / ((1 + discount_rate) ** (i + 1))
            
        # Calculate PV of Terminal Value
        # Terminal value is usually at the end of the last period
        pv_terminal_value = terminal_value / ((1 + discount_rate) ** len(free_cash_flows))
        
        enterprise_value = pv_cash_flows + pv_terminal_value
        
        return {
            "pv_forecast_period": round(pv_cash_flows, 2),
            "pv_terminal_value": round(pv_terminal_value, 2),
            "enterprise_value": round(enterprise_value, 2)
        }

    def generate_dcf_projections(self,
                               initial_fcf: float,
                               growth_rates: List[float],
                               wacc: float,
                               terminal_growth_rate: float) -> Dict[str, Any]:
        """
        Generates a full DCF model from growth assumptions.
        """
        if wacc <= terminal_growth_rate:
            raise ValueError(f"WACC ({wacc}) must be strictly greater than Terminal Growth Rate ({terminal_growth_rate}) for Gordon Growth Model.")

        fcf_projections = []
        current_fcf = initial_fcf
        
        for rate in growth_rates:
            current_fcf = current_fcf * (1 + rate)
            fcf_projections.append(current_fcf)
            
        # Terminal Value (Gordon Growth Method)
        last_fcf = fcf_projections[-1]
        terminal_value = (last_fcf * (1 + terminal_growth_rate)) / (wacc - terminal_growth_rate)
        
        valuation = self.calculate_dcf(fcf_projections, terminal_value, wacc)
        
        return {
            "projections": [round(x, 2) for x in fcf_projections],
            "terminal_value_nominal": round(terminal_value, 2),
            "valuation_summary": valuation
        }

    def sensitivity_analysis(self,
                           base_inputs: Dict[str, Any],
                           variable_1: str,
                           range_1: List[float],
                           variable_2: str,
                           range_2: List[float]) -> pd.DataFrame:
        """
        Performs a 2-variable sensitivity analysis on the DCF Enterprise Value.
        Base inputs must contain 'initial_fcf', 'growth_rates' (base), 'wacc', 'terminal_growth_rate'.
        
        Variables supported: 'wacc', 'terminal_growth_rate'.
        """
        results = {}
        
        for v1_val in range_1:
            row_results = {}
            for v2_val in range_2:
                # Copy base inputs
                inputs = base_inputs.copy()
                
                # Update variables
                if variable_1 == 'wacc': inputs['wacc'] = v1_val
                elif variable_1 == 'terminal_growth_rate': inputs['terminal_growth_rate'] = v1_val
                
                if variable_2 == 'wacc': inputs['wacc'] = v2_val
                elif variable_2 == 'terminal_growth_rate': inputs['terminal_growth_rate'] = v2_val
                
                # Run Model
                model_output = self.generate_dcf_projections(
                    inputs['initial_fcf'],
                    inputs['growth_rates'],
                    inputs['wacc'],
                    inputs['terminal_growth_rate']
                )
                row_results[v2_val] = model_output['valuation_summary']['enterprise_value']
            
            results[v1_val] = row_results
            
        # Create DataFrame (Index = V1, Columns = V2)
        df = pd.DataFrame.from_dict(results, orient='index')
        df.index.name = variable_1
        df.columns.name = variable_2
        return df

if __name__ == "__main__":
    fm = FinancialModeling()
    
    # Test Case: Tech Company
    # Initial FCF: $100M
    # Growth: 20% for 5 years
    # WACC: 10%
    # Terminal Growth: 3%
    
    print("--- DCF Model Test ---")
    inputs = {
        "initial_fcf": 100,
        "growth_rates": [0.20] * 5,
        "wacc": 0.10,
        "terminal_growth_rate": 0.03
    }
    
    result = fm.generate_dcf_projections(**inputs)
    print("Projections:", result["projections"])
    print("Valuation:", result["valuation_summary"])
    
    print("\n--- Sensitivity Analysis (WACC vs Terminal Growth) ---")
    wacc_range = [0.08, 0.10, 0.12]
    growth_range = [0.02, 0.03, 0.04]
    
    table = fm.sensitivity_analysis(inputs, 'wacc', wacc_range, 'terminal_growth_rate', growth_range)
    print(table)
