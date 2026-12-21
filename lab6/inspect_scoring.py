"""Report repeated AST statement sequences in the three BM25 scoring methods."""
import ast
from pathlib import Path
from collections import defaultdict

source = Path("haystack/document_stores/in_memory/document_store.py")
tree = ast.parse(source.read_text(encoding="utf-8"))
names = {"_score_bm25l", "_score_bm25okapi", "_score_bm25plus"}
groups = defaultdict(list)
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name in names:
        # Last four statements were chosen from the original common scoring
        # block: stats lookup, result initialization, loops, return.
        if len(node.body) >= 4:
            block = node.body[-4:]
            groups[ast.dump(ast.Module(body=block, type_ignores=[]), include_attributes=False)].append(
                (node.name, block[0].lineno, block[-1].end_lineno)
            )
        print(f"{node.name}: {node.end_lineno - node.lineno + 1} source lines (including docstring)")
duplicates = [group for group in groups.values() if len(group) > 1]
print("Exact repeated four-statement block groups:", len(duplicates))
print("Copies in repeated groups:", sum(map(len, duplicates)))
for group in duplicates:
    print(group)
