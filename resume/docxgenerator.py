"""
DOCX Generator - Convert Markdown Dossier to Word Document
Header logos side by side using tab stops - NO TABLE
Key fix: Clears default Header style tabs that conflict with custom tab
"""

from pathlib import Path
import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from config import OUTPUT_DIR

# Branding Colors
DARK_GRAY_RGB = (44, 44, 44)
BLACK_RGB = (0, 0, 0)

# Header Logos
LEFT_LOGO = Path(__file__).parent / "TH_LOGO.png"
RIGHT_LOGO = Path(__file__).parent / "TH_Great.png"


class DOCXGenerator:

    def __init__(self):
        self.output_dir = OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True)

    def clean_text(self, text):
        if not isinstance(text, str):
            return str(text)
        text = re.sub(r'\*\*(.*?)\*\*', r'<BOLD>\1</BOLD>', text)
        for br in ['<br/>', '<br>', '<br />', '<BR/>', '<BR>', '<BR />']:
            text = text.replace(br, ' ')
        for ch in ['■', '◆', '▪', '▸', '→', '➔']:
            text = text.replace(ch, '')
        while '  ' in text:
            text = text.replace('  ', ' ')
        return text.strip()

    def add_header_logos(self, doc):
        """
        Add logos side by side - NO TABLE NO BORDERS
        Fix: Removes Header style default tabs that break right-alignment
        """
        section = doc.sections[0]
        header = section.header

        # Clear all existing header content
        for para in header.paragraphs:
            para.clear()

        para = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.space_before = Pt(0)

        pPr = para._element.get_or_add_pPr()

        # ✅ FIX 1: Remove Header paragraph style (has conflicting default tabs)
        existing_style = pPr.find(qn('w:pStyle'))
        if existing_style is not None:
            pPr.remove(existing_style)

        # ✅ FIX 2: Remove any existing tabs
        existing_tabs = pPr.find(qn('w:tabs'))
        if existing_tabs is not None:
            pPr.remove(existing_tabs)

        # ✅ FIX 3: Clear Word default Header tabs + set our right tab
        tabs = OxmlElement('w:tabs')

        # Clear default center tab at 4543
        t1 = OxmlElement('w:tab')
        t1.set(qn('w:val'), 'clear')
        t1.set(qn('w:pos'), '4543')
        tabs.append(t1)

        # Clear default right tab at 9086
        t2 = OxmlElement('w:tab')
        t2.set(qn('w:val'), 'clear')
        t2.set(qn('w:pos'), '9086')
        tabs.append(t2)

        # Our right tab at content width (US Letter: 12240 - 677*2 = 10886)
        t3 = OxmlElement('w:tab')
        t3.set(qn('w:val'), 'right')
        t3.set(qn('w:pos'), '10886')
        tabs.append(t3)

        pPr.append(tabs)

        # Left logo
        if LEFT_LOGO.exists():
            para.add_run().add_picture(str(LEFT_LOGO), height=Inches(0.95))

        # Tab pushes right logo to far right
        para.add_run('\t')

        # Right logo
        if RIGHT_LOGO.exists():
            para.add_run().add_picture(str(RIGHT_LOGO), height=Inches(0.95))

        # Spacing after logos
        sp = header.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.space_before = Pt(0)

    def add_formatted_text(self, doc, text, font_size=9, bold=False, color=DARK_GRAY_RGB, space_after=4):
        p = doc.add_paragraph()
        parts = re.split(r'(<BOLD>.*?</BOLD>)', text)
        for part in parts:
            if part.startswith('<BOLD>') and part.endswith('</BOLD>'):
                content = part.replace('<BOLD>', '').replace('</BOLD>', '')
                run = p.add_run(content)
                run.font.bold = True
                run.font.size = Pt(font_size)
                run.font.color.rgb = RGBColor(*color)
            elif part:
                run = p.add_run(part)
                run.font.bold = bold
                run.font.size = Pt(font_size)
                run.font.color.rgb = RGBColor(*color)
        p.paragraph_format.space_after = Pt(space_after)
        return p

    def markdown_to_docx(self, markdown_text):
        doc = Document()
        self.add_header_logos(doc)

        section = doc.sections[0]
        section.top_margin = Inches(1.6)
        section.left_margin = Inches(0.47)
        section.right_margin = Inches(0.47)
        section.bottom_margin = Inches(0.47)

        lines = markdown_text.split('\n')
        i = 0
        just_finished_company = False
        in_experience_section = False
        is_first_line = True

        while i < len(lines):
            line = lines[i].strip()

            if not line:
                i += 1
                continue

            # NAME - BOLD BLACK 14pt
            if is_first_line and not line.startswith('Experience:') and not line.startswith('Education:'):
                name = self.clean_text(line.replace('📄', '').replace('#', ''))
                p = doc.add_paragraph()
                run = p.add_run(name)
                run.font.bold = True
                run.font.size = Pt(14)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(8)
                is_first_line = False
                i += 1
                continue

            # Experience line - BOLD BLACK 11pt
            if line.startswith('Experience:'):
                p = doc.add_paragraph()
                run = p.add_run(self.clean_text(line))
                run.font.bold = True
                run.font.size = Pt(11)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(2)
                i += 1
                continue

            # Education line - BOLD BLACK 11pt
            if line.startswith('Education:'):
                p = doc.add_paragraph()
                run = p.add_run(self.clean_text(line))
                run.font.bold = True
                run.font.size = Pt(11)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(10)
                i += 1
                continue

            # Section headers - BOLD BLACK 12pt
            if line.isupper() and line.endswith(':'):
                header_text = self.clean_text(line.replace(':', ''))
                p = doc.add_paragraph()
                run = p.add_run(f"{header_text.upper()}:")
                run.font.bold = True
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.space_before = Pt(12)
                if 'EXPERIENCE' in line.upper():
                    in_experience_section = True
                    just_finished_company = False
                elif any(s in line.upper() for s in ['PROJECTS', 'ACHIEVEMENTS', 'CERTIFICATIONS']):
                    in_experience_section = False
                    just_finished_company = False
                i += 1
                continue

            # Section headers with emojis or ##
            if any(e in line for e in ['💼', '📅', '🎓']) or line.startswith('##'):
                header = line
                for e in ['💼', '📅', '🎓', '#']:
                    header = header.replace(e, '')
                p = doc.add_paragraph()
                run = p.add_run(self.clean_text(header))
                run.font.bold = True
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.space_before = Pt(12)
                i += 1
                continue

            # Company in EXPERIENCE
            if in_experience_section and line.startswith('**Company:'):
                if just_finished_company:
                    sp = doc.add_paragraph()
                    sp.paragraph_format.space_after = Pt(10)
                self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
                just_finished_company = False
                i += 1
                continue

            if in_experience_section and line.startswith('**Designation:'):
                self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
                i += 1
                continue

            if in_experience_section and (line.startswith('**Duration:') or line.startswith('**Technologies Used:')):
                self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
                i += 1
                continue

            # Bullet points in EXPERIENCE
            if in_experience_section and line.startswith('•'):
                self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith('**Company:'):
                    just_finished_company = True
                i += 1
                continue

            # Bullet points outside EXPERIENCE
            if line.startswith('•'):
                self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
                i += 1
                continue

            # Body text
            self.add_formatted_text(doc, self.clean_text(line), font_size=9, color=DARK_GRAY_RGB, space_after=4)
            i += 1

        return doc

    def generate_docx(self, markdown_text, output_filename=None, candidate_name=None):
        if not output_filename:
            output_filename = "Candidate_Dossier.docx"
        output_path = self.output_dir / output_filename
        doc = self.markdown_to_docx(markdown_text)
        doc.save(str(output_path))
        return str(output_path)


def create_docx(markdown_text, output_filename=None, candidate_name=None):
    return DOCXGenerator().generate_docx(markdown_text, output_filename, candidate_name)