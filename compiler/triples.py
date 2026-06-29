def format_triples(quads):
    """
    Convert a list of QuadrupleObj into a list of Triples.
    In Triples, we do not use temporary variables. Instead, we refer to
    previous operations by their triple index, e.g. '(0)', '(1)'.
    """
    triples = []
    temp_map = {} # Maps temp variable names (e.g., 't0') to triple reference (e.g., '(0)')

    for idx, q in enumerate(quads):
        # Resolve arguments
        arg1_resolved = temp_map.get(q.arg1, q.arg1)
        arg2_resolved = temp_map.get(q.arg2, q.arg2)

        # For assignments, e.g., result = arg1 (where result is a variable name, and arg1 is a temp or value)
        if q.op == '=':
            triple_op = '='
            triple_arg1 = q.result # Target variable
            triple_arg2 = arg1_resolved # Value being assigned
        else:
            triple_op = q.op
            triple_arg1 = arg1_resolved
            triple_arg2 = arg2_resolved

        triples.append({
            'index': idx,
            'op': triple_op,
            'arg1': triple_arg1,
            'arg2': triple_arg2
        })

        # If the result of this operation is a temporary variable, map it
        # Temporary variables typically start with 't' followed by digits
        if q.result.startswith('t') and q.result[1:].isdigit():
            temp_map[q.result] = f"({idx})"

    return triples

def format_indirect_triples(triples, start_index=100):
    """
    Format Triples into Indirect Triples.
    Indirect Triples consist of:
    1. A Triples Table (with indices starting at start_index, and references updated)
    2. An array of statement pointers (e.g., [100, 101, 102])
    """
    # 1. Map old triple indices to new indirect indices (e.g. 0 -> 100)
    index_map = {idx: start_index + idx for idx in range(len(triples))}
    
    indirect_triples_table = []
    statement_pointers = []

    for t in triples:
        old_idx = t['index']
        new_idx = index_map[old_idx]
        statement_pointers.append(new_idx)

        # Resolve any references in arguments, e.g., '(0)' -> '(100)'
        arg1_resolved = t['arg1']
        arg2_resolved = t['arg2']

        if isinstance(arg1_resolved, str) and arg1_resolved.startswith('(') and arg1_resolved.endswith(')'):
            try:
                ref_idx = int(arg1_resolved[1:-1])
                if ref_idx in index_map:
                    arg1_resolved = f"({index_map[ref_idx]})"
            except ValueError:
                pass

        if isinstance(arg2_resolved, str) and arg2_resolved.startswith('(') and arg2_resolved.endswith(')'):
            try:
                ref_idx = int(arg2_resolved[1:-1])
                if ref_idx in index_map:
                    arg2_resolved = f"({index_map[ref_idx]})"
            except ValueError:
                pass

        indirect_triples_table.append({
            'index': new_idx,
            'op': t['op'],
            'arg1': arg1_resolved,
            'arg2': arg2_resolved
        })

    return {
        'statement_pointers': statement_pointers,
        'triples_table': indirect_triples_table
    }
