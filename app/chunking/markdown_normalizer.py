import re


class MarkdownNormalizer:
    def normalize(self, markdown: str) -> str:
        cleaned = markdown.replace("\r\n", "\n")

        # Remove trailing spaces from each line.
        cleaned = "\n".join(
            line.rstrip()
            for line in cleaned.splitlines()
        )

        # Reduce 3 or more blank lines to 2.
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

        return cleaned.strip()