"""
Service for exporting Rich Notes to Markdown and PDF.
"""

import io
from typing import Dict, Any, List

# ReportLab imports for PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
    from reportlab.lib import colors
except ImportError:
    # Fallback if reportlab is not installed
    SimpleDocTemplate = None


class NoteExportService:
    """Service to handle note exports."""

    @staticmethod
    def _parse_tiptap_node(node: Dict[str, Any]) -> str:
        """Recursively parse TipTap JSON node to Markdown."""
        node_type = node.get("type")
        content = node.get("content", [])
        text = ""
        
        # Process child nodes
        child_text = ""
        if content:
            for child in content:
                child_text += NoteExportService._parse_tiptap_node(child)
        
        # Handle leaf nodes (text)
        if node_type == "text":
            text = node.get("text", "")
            marks = node.get("marks", [])
            for mark in marks:
                mark_type = mark.get("type")
                if mark_type == "bold":
                    text = f"**{text}**"
                elif mark_type == "italic":
                    text = f"*{text}*"
                elif mark_type == "strike":
                    text = f"~~{text}~~"
                elif mark_type == "code":
                    text = f"`{text}`"
                elif mark_type == "link":
                    href = mark.get("attrs", {}).get("href", "")
                    text = f"[{text}]({href})"
            return text

        # Handle block nodes
        if node_type == "doc":
            return child_text
        elif node_type == "paragraph":
            return f"{child_text}\n\n"
        elif node_type == "heading":
            level = node.get("attrs", {}).get("level", 1)
            return f"{'#' * level} {child_text}\n\n"
        elif node_type == "bulletList":
            return f"{child_text}\n"
        elif node_type == "orderedList":
            return f"{child_text}\n"
        elif node_type == "listItem":
            # We need to know if parent is bullet or ordered, but simple parser assumes bullet for now
            # A robust parser would pass context down
            return f"- {child_text.strip()}\n"
        elif node_type == "codeBlock":
            language = node.get("attrs", {}).get("language", "")
            return f"```{language}\n{child_text}```\n\n"
        elif node_type == "blockquote":
            lines = child_text.strip().split('\n')
            quoted = '\n'.join([f"> {line}" for line in lines])
            return f"{quoted}\n\n"
        elif node_type == "horizontalRule":
            return "---\n\n"
        elif node_type == "image":
            src = node.get("attrs", {}).get("src", "")
            alt = node.get("attrs", {}).get("alt", "image")
            return f"![{alt}]({src})\n\n"
        
        return child_text

    @staticmethod
    def to_markdown(note_content: Dict[str, Any]) -> str:
        """Convert TipTap JSON to Markdown string."""
        return NoteExportService._parse_tiptap_node(note_content)

    @staticmethod
    def to_pdf(note_content: Dict[str, Any]) -> bytes:
        """Convert TipTap JSON to PDF bytes."""
        if not SimpleDocTemplate:
            raise ImportError("ReportLab is not installed. Cannot generate PDF.")

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
        
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
        styles.add(ParagraphStyle(name='Code', fontName='Courier', fontSize=10, backColor=colors.lightgrey))
        
        story = []
        
        def process_node(node):
            node_type = node.get("type")
            content = node.get("content", [])
            
            # Helper to get plain text from children
            def get_text(n):
                t = ""
                if n.get("type") == "text":
                    text = n.get("text", "")
                    marks = n.get("marks", [])
                    # Basic styling for PDF
                    for mark in marks:
                        m_type = mark.get("type")
                        if m_type == "bold":
                            text = f"<b>{text}</b>"
                        elif m_type == "italic":
                            text = f"<i>{text}</i>"
                        elif m_type == "strike":
                            text = f"<strike>{text}</strike>"
                        elif m_type == "code":
                            text = f"<font face='Courier'>{text}</font>"
                    return text
                
                for c in n.get("content", []):
                    t += get_text(c)
                return t

            if node_type == "paragraph":
                text = get_text(node)
                if text.strip():
                    story.append(Paragraph(text, styles["Normal"]))
                    story.append(Spacer(1, 12))
            
            elif node_type == "heading":
                level = node.get("attrs", {}).get("level", 1)
                text = get_text(node)
                style_name = f"Heading{min(level, 6)}"
                story.append(Paragraph(text, styles[style_name]))
                story.append(Spacer(1, 12))
            
            elif node_type == "bulletList":
                items = []
                for item in content:
                    if item.get("type") == "listItem":
                        item_text = get_text(item)
                        items.append(ListItem(Paragraph(item_text, styles["Normal"]), bulletColor=colors.black))
                story.append(ListFlowable(items, bulletType='bullet', start='circle'))
                story.append(Spacer(1, 12))
                
            elif node_type == "orderedList":
                items = []
                for item in content:
                    if item.get("type") == "listItem":
                        item_text = get_text(item)
                        items.append(ListItem(Paragraph(item_text, styles["Normal"])))
                story.append(ListFlowable(items, bulletType='1'))
                story.append(Spacer(1, 12))
                
            elif node_type == "codeBlock":
                text = get_text(node)
                # Replace newlines with <br/> for Paragraph
                text = text.replace('\n', '<br/>')
                story.append(Paragraph(text, styles["Code"]))
                story.append(Spacer(1, 12))
                
            elif node_type == "blockquote":
                text = get_text(node)
                story.append(Paragraph(f"<i>{text}</i>", styles["BodyText"]))
                story.append(Spacer(1, 12))
                
            elif node_type == "horizontalRule":
                # Draw a line (simplified as a spacer for now or empty para with border)
                story.append(Spacer(1, 24))

            elif node_type == "doc":
                for child in content:
                    process_node(child)

        process_node(note_content)
        
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
