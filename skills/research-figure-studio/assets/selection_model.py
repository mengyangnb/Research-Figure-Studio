"""Illustrative calculation for the editor's selection example. Rows are one-based."""
def select_mean(matrix):
    a, b = matrix[1], matrix[4]
    if not a or len(a)!=len(b):
        raise ValueError("Expected two rows of the same positive length")
    return [(x + y) / 2 for x, y in zip(a, b)]
