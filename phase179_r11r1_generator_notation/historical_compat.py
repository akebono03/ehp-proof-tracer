"""A lexical adapter for the pinned R3R53 historical audit only."""


def historical_kernel_style(value, previous_classifier):
    """Accept the reviewed brace notation without rewriting any rendered text.

    Preserve every already recognized historical classification. Do not infer
    subgroup structure from this display or alter any ProofStep.
    """
    style = previous_classifier(value)
    if style != 'other':
        return style
    if not isinstance(value, str) or r'\ker' not in value or '=' not in value:
        return style
    rhs = value.rsplit('=', 1)[1].strip()
    if rhs.endswith('$.'):
        rhs = rhs[:-2].rstrip()
    elif rhs.endswith('$'):
        rhs = rhs[:-1].rstrip()
    if (rhs.startswith(r'\{') and rhs.endswith(r'\}')
            and rhs[2:-2].strip()
            and r'\mathbb{Z}' not in rhs
            and r'\langle' not in rhs and r'\rangle' not in rhs):
        return 'subgroup'
    return style
