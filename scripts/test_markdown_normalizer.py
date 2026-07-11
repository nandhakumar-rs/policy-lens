from app.chunking.markdown_normalizer import MarkdownNormalizer


sample = """
# Leave Policy


Employees receive 20 days.   



## Carry Forward
"""

normalizer = MarkdownNormalizer()

print(normalizer.normalize(sample))