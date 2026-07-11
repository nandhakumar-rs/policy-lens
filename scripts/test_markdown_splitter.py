from app.chunking.markdown_normalizer import MarkdownNormalizer
from app.chunking.markdown_splitter import MarkdownSplitter


markdown = """
# Leave Policy

Employees receive 20 days.

## Carry Forward

Up to 30 days may be carried forward.
"""

normalized = MarkdownNormalizer().normalize(markdown)

chunks = MarkdownSplitter().split(
    markdown=normalized,
    page_number=1,
)

for chunk in chunks:
    print(chunk.model_dump_json(indent=2))