from typing import Any, Dict, List, Tuple 

def validate_tool_call(payload: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:  
    """  
    Returns (clean, errors). 'clean' strictly follows the 
    schema with defaults applied.  
    - Trim strings; coerce numeric strings to ints.  
    - Remove unknown keys.  
    - If action=='answer', ignore 'q' if present (no error).  
    - On fatal errors (e.g., missing/invalid 'action', or 
    missing/empty 'q' for search), return ({}, errors).  
    """
    clean = {}
    errors = []

    # remove unknown keys
    for key, val in payload.items():
        if key == "action":
            clean["action"] = val
        elif key == "q":
            clean["q"] = val
        elif key == "k":
            clean["k"] = val
            
    # validate action existence and type
    action = clean.get("action", None)
    if action is None:
        errors.append("Missing 'action' parameter!")
    elif not isinstance(action, str):
        errors.append("'action' parameter must be a string!")
        action = None
    else:
        # validate action value
        action = action.strip().lower()
        clean["action"] = action

        if action not in ["search", "answer"]:
            errors.append("Action must be either 'search' or 'answer'!")
        if action == "search":
            # validate q since action is search
            q = clean.get("q", None)

            if q is None:
                errors.append("'q' parameter must be provided when 'action' is 'search'!")
            elif not isinstance(q, str):
                errors.append("'q' parameter must be a string!")
            elif len(q) == 0:
                errors.append("'q' parameter cannot be empty!")
            else:
                clean["q"] = q.strip()
                
    # any errors at this point are fatal errors; return {}
    if errors:
        return ({}, errors)
                
    # validate k (optional)
    k = clean.get("k", None)
    if k is None:
        k = 3
    else:
        try:
            k = int(float(k))
        except:
            errors.append("'k' must be a numeric value! Default (3) assumed.")
            k = 3
        else:
            if k < 1 or k > 5:
                errors.append("'k' must be between 1 and 5 inclusive! Default (3) assumed.")
                k = 3
        
    clean["k"] = k
    
    return (clean, errors)
            