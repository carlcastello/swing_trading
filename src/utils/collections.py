def remove_none(obj, remove_empty=False):
    """
    Recursively remove None values from dicts/lists.
    If remove_empty is True, also drop empty dicts/lists produced by removal.
    """
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if v is None:
                continue
            v2 = remove_none(v, remove_empty)
            if remove_empty and (v2 == {} or v2 == []):
                continue
            out[k] = v2
        return out
    if isinstance(obj, list):
        new_list = [remove_none(v, remove_empty) for v in obj if v is not None]
        if remove_empty:
            new_list = [v for v in new_list if v != {} and v != []]
        return new_list
    return obj

def remove_empty_lists(obj):
    """
    Recursively remove empty lists from dicts/lists.
    - For dicts: drops keys whose value is an empty list after recursion.
    - For lists: removes any elements that are (or become) empty lists.
    Leaves other values untouched.
    """
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            v2 = remove_empty_lists(v)
            if v2 == []:
                # skip keys with empty-list values
                continue
            out[k] = v2
        return out
    if isinstance(obj, list):
        # recurse into elements then drop any that are empty lists
        new_list = [remove_empty_lists(v) for v in obj]
        return [v for v in new_list if v != []]
    return obj