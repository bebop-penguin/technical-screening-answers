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
    else:
        # validate action value
        action = action.strip().lower()
        clean["action"] = action

        if action not in ["search", "answer"]:
            errors.append("Action must be either 'search' or 'answer'!")

        q = clean.get("q", None)
        if action == "search":
            # validate q since action is search
            if q is None:
                errors.append("'q' parameter must be provided when 'action' is 'search'!")
            elif not isinstance(q, str):
                errors.append("'q' parameter must be a string!")
            elif len(q) == 0:
                errors.append("'q' parameter cannot be empty!")
            else:
                clean["q"] = q.strip()
        else:
            if q is not None:
                del clean["q"]
                
    # any errors at this point are fatal errors; return {}
    if errors:
        return ({}, errors)
                
    # validate k (optional)
    k = clean.get("k", None)
    if k is None:
        k = 3
    else:
        # coerce integer strings to ints
        if isinstance(k, str):
            if k.isdecimal():
                k = int(k)

        # then check value of the int
        if isinstance(k, int):
            if k < 1 or k > 5:
                errors.append("'k' must be between 1 and 5 inclusive!")
                return ({}, errors)
        else:
            # k is of an invalid type
            errors.append("'k' must be an integer value between 1 and 5 inclusive!")
            return ({}, errors)
        
    clean["k"] = k
    
    return (clean, errors)
            