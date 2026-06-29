def format_quadruples(quads):
    """
    Format a list of QuadrupleObj into a JSON-serializable list of dictionaries.
    """
    formatted = []
    for idx, q in enumerate(quads):
        formatted.append({
            'index': idx,
            'op': q.op,
            'arg1': q.arg1,
            'arg2': q.arg2,
            'result': q.result
        })
    return formatted
