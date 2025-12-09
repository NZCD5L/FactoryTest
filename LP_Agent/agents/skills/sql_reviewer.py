import sqlparse
import re
from typing import List, Dict, Any

class SQLReviewer:
    """
    Analyzes SQL queries for common performance anti-patterns and efficiency issues.
    Based on the SQL Optimization Patterns guide.
    """

    def __init__(self):
        pass

    def review_query(self, query: str) -> Dict[str, Any]:
        """
        Analyzes a SQL query and returns optimization feedback.
        """
        # Parse query to ensure it's valid SQL syntax (basic check)
        parsed = sqlparse.parse(query)
        if not parsed:
            return {"valid": False, "error": "Could not parse SQL query"}

        warnings = []
        suggestions = []
        
        # Normalize for regex analysis
        q_upper = query.upper()
        
        # 1. Check for SELECT *
        if re.search(r"SELECT\s+\*", q_upper):
            warnings.append("Usage of 'SELECT *' detected.")
            suggestions.append("Explicitly list only the columns you need (e.g., SELECT id, name FROM...). This reduces I/O and network payload.")

        # 2. Check for Leading Wildcards in LIKE
        # Matches LIKE '%value' or LIKE "%value"
        if re.search(r"LIKE\s+['\"]%.*['\"]", q_upper):
            warnings.append("Leading wildcard detected in LIKE clause.")
            suggestions.append("Leading wildcards ('%abc') prevent index usage. Consider full-text search (TSVECTOR) or inverted indexes.")

        # 3. Check for Functions on Columns in WHERE
        # Regex looks for patterns like: WHERE LOWER(col) = ... or WHERE YEAR(date) > ...
        # This is a heuristic.
        if re.search(r"WHERE\s+.*\w+\(\s*[a-zA-Z0-9_]+\s*\)\s*[=<>!]", q_upper):
            warnings.append("Function call on a column detected in WHERE clause.")
            suggestions.append("Functions prevent standard index usage (e.g., WHERE LOWER(email) = ...). Use a functional index or store the normalized value.")

        # 4. Check for missing LIMIT on large SELECTs
        # Only if it's a SELECT, not an aggregate, and no LIMIT present.
        is_select = q_upper.strip().startswith("SELECT")
        has_limit = "LIMIT" in q_upper
        is_aggregate = any(x in q_upper for x in ["COUNT(", "SUM(", "AVG(", "MAX(", "MIN("])
        
        if is_select and not has_limit and not is_aggregate:
            warnings.append("No LIMIT clause detected on SELECT query.")
            suggestions.append("Add a LIMIT clause to prevent fetching huge datasets accidentally, or ensure the WHERE clause is highly selective.")

        # 5. Check for COUNT(*) on potentially large tables
        # This is harder to know without schema, but we can warn if it's just COUNT(*)
        if "COUNT(*)" in q_upper or "COUNT(1)" in q_upper:
            suggestions.append("If the table is large, COUNT(*) can be slow. For estimates, consider using metadata statistics (e.g., pg_class) if exact precision isn't required.")

        return {
            "query": query,
            "is_optimized": len(warnings) == 0,
            "warnings": warnings,
            "suggestions": suggestions
        }

if __name__ == "__main__":
    # Quick Test
    reviewer = SQLReviewer()
    
    test_queries = [
        "SELECT * FROM users WHERE email = 'test@example.com'",
        "SELECT id, name FROM users WHERE LOWER(email) = 'test@example.com'",
        "SELECT * FROM logs WHERE message LIKE '%error%'",
        "SELECT count(*) FROM orders"
    ]
    
    print("--- SQL Reviewer Test ---")
    for q in test_queries:
        print(f"\nQuery: {q}")
        result = reviewer.review_query(q)
        if not result["is_optimized"]:
            print("⚠️  Issues Found:")
            for w, s in zip(result["warnings"], result["suggestions"]):
                print(f"  - {w} -> {s}")
        else:
            print("✅ Query looks good.")
