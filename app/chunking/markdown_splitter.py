import re

from app.schemas.chunks import DocumentChunk


class MarkdownSplitter:
    def __init__(self, max_characters: int = 1200) -> None:
        self.max_characters = max_characters

    def split(
        self,
        markdown: str,
        page_number: int,
    ) -> list[DocumentChunk]:
        sections = self._split_into_sections(markdown)
        chunks: list[DocumentChunk] = []
        chunk_index = 1

        for section in sections:
            section_parts = self._split_section(section["content"])

            for part in section_parts:
                content = part.strip()

                if not content:
                    continue

                chunks.append(
                    DocumentChunk(
                        chunk_id=f"page-{page_number}-chunk-{chunk_index}",
                        page_number=page_number,
                        section_title=section["title"],
                        content_type=self._detect_content_type(content),
                        content=content,
                        character_count=len(content),
                    )
                )

                chunk_index += 1

        return chunks

    def _split_into_sections(
        self,
        markdown: str,
    ) -> list[dict[str, str | None]]:
        sections: list[dict[str, str | None]] = []
        current_title: str | None = None
        current_lines: list[str] = []

        for line in markdown.splitlines():
            heading_match = re.match(r"^#{1,6}\s+(.+)$", line)

            if heading_match:
                if current_lines:
                    sections.append(
                        {
                            "title": current_title,
                            "content": "\n".join(current_lines),
                        }
                    )

                current_title = heading_match.group(1).strip()
                current_lines = [line]
            else:
                current_lines.append(line)

        if current_lines:
            sections.append(
                {
                    "title": current_title,
                    "content": "\n".join(current_lines),
                }
            )

        return sections

    def _split_section(self, content: str) -> list[str]:
        blocks = self._extract_blocks(content)

        chunks: list[str] = []
        current_chunk = ""

        for block in blocks:
            candidate = (
                f"{current_chunk}\n\n{block}".strip()
                if current_chunk
                else block
            )

            if len(candidate) <= self.max_characters:
                current_chunk = candidate
                continue

            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = block

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _extract_blocks(self, content: str) -> list[str]:
        lines = content.splitlines()
        blocks: list[str] = []
        current_lines: list[str] = []
        inside_table = False

        for line in lines:
            is_table_line = line.strip().startswith("|")

            if is_table_line:
                inside_table = True
                current_lines.append(line)
                continue

            if inside_table:
                blocks.append("\n".join(current_lines).strip())
                current_lines = []
                inside_table = False

            if not line.strip():
                if current_lines:
                    blocks.append("\n".join(current_lines).strip())
                    current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            blocks.append("\n".join(current_lines).strip())

        return blocks

    def _detect_content_type(self, content: str) -> str:
        table_lines = [
            line
            for line in content.splitlines()
            if line.strip().startswith("|")
        ]

        return "table" if len(table_lines) >= 2 else "text"