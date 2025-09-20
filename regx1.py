import streamlit as st
import re
import json

def convert_number(value):
    """Convert string values with suffixes (B, M, K, T) into numbers."""
    multipliers = {"B": 1e9, "M": 1e6, "K": 1e3, "T": 1e12}
    if not value or not isinstance(value, str):
        return None  
    value = value.strip().upper()
    try:
        for suffix, multiplier in multipliers.items():
            if value.endswith(suffix):
                num_part = value[:-1]
                if num_part.replace('.', '', 1).isdigit():
                    return float(num_part) * multiplier
        return float(value)
    except ValueError:
        return value

# Define operator and field mappings
operator_mapping = {
    "above": "gt", "below": "lt", "greater than": "gt", "less than": "lt",
    "greater than equal to": "gte", "less than equal to": "lte",
    "at most": "lte", "at least": "gte", "equal to": "exact", "not equal to": "ne",
    "between": "range", "within": "range", "from": "range", "is": "exact",
    "is greater than": "gt", "is smaller than": "lt"
}

field_mapping = {
    "industry": "industry",
    "sector": "sector",
    "previous close": "previousClose",
    "day low": "dayLow",
    "rsi": "RSI",
    "52-week low % away": "percent_away_from_52_week_low",
    "52-week high % away": "percent_away_from_52_week_high",
    "50-day avg % away": "percent_away_from_50_d_avg",
    "200-day avg % away": "percent_away_from_200_d_avg",
    "target mean price % away": "percent_away_from_target_mean_price",
    "day high": "dayHigh",
    "dividend rate": "dividendRate",
    "dividend yield": "dividendYield",
    "trailing pe": "trailingPE",
    "forward pe": "forwardPE",
    "average volume": "averageVolume",
    "average volume 10 days": "averageVolume10days",
    "market cap": "marketCap",
    "52-week low": "fiftyTwoWeekLow",
    "52-week high": "fiftyTwoWeekHigh",
    "price to sales": "priceToSalesTrailing12Months",
    "50-day avg": "fiftyDayAverage",
    "200-day avg": "twoHundredDayAverage",
    "profit margins": "profitMargins",
    "book value": "bookValue",
    "price to book": "priceToBook",
    "earnings quarterly growth": "earningsQuarterlyGrowth",
    "trailing eps": "trailingEps",
    "forward eps": "forwardEps",
    "quote type": "quoteType",
    "symbol": "symbol",
    "short name": "shortName",
    "current price": "currentPrice",
    "target high price": "targetHighPrice",
    "target low price": "targetLowPrice",
    "target mean price": "targetMeanPrice",
    "target median price": "targetMedianPrice",
    "recommendation mean": "recommendationMean",
    "recommendation key": "recommendationKey",
    "number of analyst opinions": "numberOfAnalystOpinions",
    "return on equity": "returnOnEquity",
    "1-year return": "oneYearReturn",
    "2-year return": "twoYearReturn",
    "3-year return": "threeYearReturn",
    "1-year vs nasdaq": "stockVsNasdaqOneYr",
    "2-year vs nasdaq": "stockVsNasdaqTwoYr",
    "3-year vs nasdaq": "stockVsNasdaqThreeYr",
    "1-year vs dow jones": "stockVsDowJonesOneYr",
    "2-year vs dow jones": "stockVsDowJonesTwoYr",
    "3-year vs dow jones": "stockVsDowJonesThreeYr",
    "1-year vs sp500": "stockVsSP500OneYr",
    "2-year vs sp500": "stockVsSP500TwoYr",
    "3-year vs sp500": "stockVsSP500ThreeYr",
    "time": "time"
}

def parse_query(query, parentheses_map=None):
    """Parses the natural language query into Django-style filters with proper AND/OR precedence."""
    if parentheses_map is None:
        parentheses_map = {}
    
    query = query.lower().strip()
    
    # First handle parentheses by extracting the most nested ones first
    while '(' in query:
        # Find the innermost parentheses
        start = query.rfind('(')
        end = query.find(')', start)
        if start == -1 or end == -1:
            break
            
        # Parse the content inside parentheses
        inner_query = query[start+1:end]
        parsed_inner = parse_query(inner_query, parentheses_map)
        
        # Replace the parenthesized part with a placeholder
        placeholder = f"__parentheses_{start}_{end}__"
        query = query[:start] + placeholder + query[end+1:]
        
        # Store the parsed result
        parentheses_map[placeholder] = parsed_inner
    
    # Now process the remaining query without parentheses
    # Split by OR first (lower precedence)
    or_parts = re.split(r'\bor\b', query, flags=re.IGNORECASE)
    or_parts = [part.strip() for part in or_parts if part.strip()]
    
    if len(or_parts) > 1:
        # We have OR conditions
        result = {"OR": []}
        for part in or_parts:
            # Check if this part is a placeholder for parenthesized content
            if part in parentheses_map:
                result["OR"].append(parentheses_map[part])
            else:
                # Process AND conditions within this OR part
                and_result = process_and_conditions(part, parentheses_map)
                if and_result:
                    result["OR"].append(and_result)
        return result
    else:
        # No OR conditions, check if we have a single parenthesized expression
        if query in parentheses_map:
            return parentheses_map[query]
        # Otherwise process AND conditions
        return process_and_conditions(query, parentheses_map)

def process_and_conditions(query_part, parentheses_map):
    """Processes a query part that might contain AND conditions."""
    and_parts = re.split(r'\band\b', query_part, flags=re.IGNORECASE)
    and_parts = [part.strip() for part in and_parts if part.strip()]
    
    if len(and_parts) > 1:
        result = {"AND": []}
        for part in and_parts:
            if part in parentheses_map:
                result["AND"].append(parentheses_map[part])
            else:
                cond = parse_single_condition(part)
                if cond:
                    result["AND"].append(cond)
        return result if result["AND"] else None
    else:
        # Check if this is a placeholder for parenthesized content
        if query_part in parentheses_map:
            return parentheses_map[query_part]
        return parse_single_condition(query_part)

def parse_single_condition(condition):
    """Parses a single condition into Django-style filter components."""
    filters = {}
    
    # Handle market cap conditions
    match_market_above = re.match(r"market\s*above\s*([\w\s,]+)", condition)
    if match_market_above:
        value = convert_number(match_market_above.group(1))
        if value is not None:
            return {"marketCap__gt": value}
    
    match_market_below = re.match(r"market\s*below\s*([\w\s,]+)", condition)
    if match_market_below:
        value = convert_number(match_market_below.group(1))
        if value is not None:
            return {"marketCap__lt": value}
    
    # Handle symbol conditions
    match_symbols = re.match(r"symbols?\s*(?:is|=|are)\s*([\w\s,]+)", condition, re.IGNORECASE)
    if match_symbols:
        symbols = [s.strip().upper() for s in match_symbols.group(1).split(",")]
        return {"symbol__in": symbols}
    
    # Handle sector/industry conditions
    match_sector = re.match(r"sector\s*(?:is|=|are)\s*([\w\s,]+)", condition, re.IGNORECASE)
    if match_sector:
        sectors = [s.strip().title() for s in match_sector.group(1).split(",")]
        return {"sector__in": sectors}
    
    match_industry = re.match(r"industry\s*(?:is|=|are)\s*([\w\s,]+)", condition, re.IGNORECASE)
    if match_industry:
        industries = [s.strip().title() for s in match_industry.group(1).split(",")]
        return {"industry__in": industries}
    
    # Handle range conditions (20 < RSI < 30)
    match_range = re.match(r"(\d+)\s*<\s*([\w\s%-]+)\s*<\s*(\d+)", condition)
    if match_range:
        lower, field, upper = match_range.groups()
        field = field_mapping.get(field.lower().strip(), field)
        return {
            f"{field}__gte": float(lower),
            f"{field}__lte": float(upper)
        }
    
    # Handle "between X and Y" conditions
    match_between = re.match(r"([\w\s%-]+)\s*(?:is\s*)?(?:from|between)\s*([\d.]+)\s*(?:to|and)\s*([\d.]+)", condition, re.IGNORECASE)
    if match_between:
        field, lower, upper = match_between.groups()
        field = field_mapping.get(field.lower().strip(), field.strip())
        lower = float(lower)
        upper = float(upper)
        
        if lower > upper:
            lower, upper = upper, lower

        return {
            f"{field}__gte": lower,
            f"{field}__lte": upper
        }
    
    # Handle standard conditions
    pattern = re.compile(r'([\w\s%-]+)\s*(?:is\s+)?(>=|<=|>|<|=|!=|greater than equal to|less than equal to|greater than|less than|at least|at most|within|from|between|above|not equal to|below|equal to)\s*([\w\s,%-]+)')
    match = pattern.search(condition)
    if match:
        field = match.group(1).lower().strip()
        field = field_mapping.get(field, field)
        operator = match.group(2).lower()
        operator = operator_mapping.get(operator, operator)
        value = convert_number(match.group(3))
        
        if field:
            django_operator = {
                ">": "gt",
                "<": "lt",
                ">=": "gte",
                "<=": "lte",
                "=": "exact",
                "!=": "ne",
                "greater than equal to": "gte",
                "less than equal to": "lte",
                "not equal to": "ne",
                "above": "gt",
                "below": "lt",
                "equal to": "exact"
            }.get(operator, operator)

            return {f"{field}__{django_operator}": value}
    
    return {}

def parse_conversational_query(query):
    """Parse human-like stock screening requests"""
    query = query.lower().strip()
    
    # Remove conversational phrases
    patterns_to_remove = [
        r'give me (the )?(list of|stocks with|companies with)',
        r'show me (the )?(stocks|companies) (with|that have)',
        r'list (me )?(all )?(stocks|companies) (with|where)',
        r'find (me )?(stocks|companies) (with|where)',
        r'what (are|is) (the )?(stocks|companies) (with|where)'
    ]
    for pattern in patterns_to_remove:
        query = re.sub(pattern, '', query)
    
    # Handle percentage cases
    query = re.sub(r'(\d+)\s*percent', r'\1%', query)
    
    # Convert "X billion/million" to numbers
    size_mapping = {
        'billion': 'B', 
        'million': 'M',
        'trillion': 'T',
        'k': 'K'
    }
    for word, suffix in size_mapping.items():
        query = re.sub(r'(\d+)\s*' + word, r'\1' + suffix, query)
    
    # Handle common phrasing alternatives
    phrasing_map = {
        r'under|below|less than': '<',
        r'over|above|more than|greater than': '>',
        r'equal to|exactly|of': '=',
        r'not equal to|is not': '!='
    }
    for phrases, symbol in phrasing_map.items():
        query = re.sub(phrases, symbol, query)
    
    # Handle "between X and Y" cases
    between_match = re.search(r'between (\d+)\s*and\s*(\d+)', query)
    if between_match:
        low, high = between_match.groups()
        query = re.sub(r'between \d+\s*and\s*\d+', 
                      f'>{low} and <{high}', query)
    
    # Handle "from X to Y" cases
    from_to_match = re.search(r'from (\d+)\s*to\s*(\d+)', query)
    if from_to_match:
        low, high = from_to_match.groups()
        query = re.sub(r'from \d+\s*to\s*\d+', 
                      f'>{low} and <{high}', query)
    
    return parse_query(query)  # Use our existing parser

def format_for_display(parsed_filters):
    """Formats the parsed filters for better display in Streamlit."""
    if isinstance(parsed_filters, dict):
        if "AND" in parsed_filters:
            return {"AND": [format_for_display(part) for part in parsed_filters["AND"]]}
        elif "OR" in parsed_filters:
            return {"OR": [format_for_display(part) for part in parsed_filters["OR"]]}
        else:
            return parsed_filters
    return parsed_filters

def generate_django_example(parsed_filters):
    """Generates Django usage example code based on parsed filters."""
    if isinstance(parsed_filters, dict):
        if "AND" in parsed_filters:
            parts = []
            for part in parsed_filters["AND"]:
                if isinstance(part, dict) and "OR" in part:
                    parts.append("(" + generate_django_example(part) + ")")
                else:
                    parts.append(generate_django_example(part))
            return " & ".join(parts)
        elif "OR" in parsed_filters:
            parts = []
            for part in parsed_filters["OR"]:
                if isinstance(part, dict) and "AND" in part:
                    parts.append("(" + generate_django_example(part) + ")")
                else:
                    parts.append(generate_django_example(part))
            return " | ".join(parts)
        else:
            # Single filter
            key, value = next(iter(parsed_filters.items()))
            if isinstance(value, list):
                return f"Q({key}__in={value})"
            else:
                return f"Q({key}={value})"
    return ""

# Streamlit UI
st.title("📈 Stock Filter Query Parser")
st.markdown("""
### Enter your stock filter query in either:
- **Technical format**: `(RSI > 30 or PE < 20) and sector is technology`
- **Conversational format**: `give me stocks with RSI above 30 and market cap over 1 billion`
""")

query_type = st.radio("Query Type:", ("Technical", "Conversational"), index=0)
query = st.text_area("Enter your query:", 
                     "(RSI > 30 or PE < 20) and sector is technology" if query_type == "Technical" 
                     else "show me stocks with RSI above 30 and market cap over 1 billion")

if st.button("Parse Query"):
    if query.strip():
        parentheses_map = {}
        
        if query_type == "Conversational":
            parsed_filters = parse_conversational_query(query)
        else:
            parsed_filters = parse_query(query, parentheses_map)
            
        st.subheader("📝 Parsed Filter Conditions")
        
        display_output = format_for_display(parsed_filters)
        st.json(display_output)
        
        st.subheader("💡 Django Usage Example")
        st.code(f"""
from django.db.models import Q

# Parsed filters:
filters = {json.dumps(parsed_filters, indent=2)}

# How to use in Django:
query = {generate_django_example(parsed_filters)}
results = Stock.objects.filter(query)
        """)
        
        st.subheader("🔍 Query Interpretation")
        st.markdown(f"""
- **Original query**: `{query}`
- **Processed as**: `{query_type}` query type
- **Field mappings applied**: Yes
- **Number conversions**: Yes (for market cap, percentages, etc.)
""")
    else:
        st.warning("Please enter a query to parse.")

st.markdown("""
### Example Queries:
**Technical Format:**
- `market cap > 1B and PE < 20`
- `(RSI > 30 or volume > 1M) and sector is technology`

**Conversational Format:**
- `show me companies with dividend yield above 3%`
- `find stocks with market cap between 1 billion and 10 billion`
- `list all technology sector stocks with PE under 20`
""")