"""
DOCX Generator - Convert Markdown Dossier to Word Document
Converts the formatted markdown dossier into a professional .docx file
"""

from pathlib import Path
import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.section import Section
from config import OUTPUT_DIR

# Branding Colors
JIO_ORANGE_RGB = (225, 162, 64)
DARK_GRAY_RGB = (44, 44, 44)
BLACK_RGB = (0, 0, 0)
MID_GRAY_RGB = (107, 114, 128)

# =========================
# Header Logos
# =========================
LEFT_LOGO = Path(__file__).parent / "TH_LOGO.png"      # Get Ahead Stay Ahead
RIGHT_LOGO = Path(__file__).parent / "TH_Great.png"    # Great Place To Work


class DOCXGenerator:
    
    def __init__(self):
        self.output_dir = OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True)
    
    def clean_text(self, text):
        """Clean text for DOCX"""
        if not isinstance(text, str):
            return str(text)
        
        # Keep markdown bold for conversion
        text = re.sub(r'\*\*(.*?)\*\*', r'<BOLD>\1</BOLD>', text)
        
        # Remove HTML breaks
        for br in ['<br/>', '<br>', '<br />', '<BR/>', '<BR>', '<BR />']:
            text = text.replace(br, ' ')
        
        # Keep bullet points (•) - don't remove them
        # Remove other special characters
        for ch in ['■', '◆', '▪', '▸', '→', '➔']:
            text = text.replace(ch, '')
        
        # Clean up spaces
        while '  ' in text:
            text = text.replace('  ', ' ')
        
        return text.strip()
    
    def add_header_logos(self, doc):
        """Add header logos to every page (in header section)"""
        section = doc.sections[0]
        header = section.header
        
        # Create a table for logo layout
        header_table = header.add_table(rows=1, cols=2, width=Inches(7.5))
        
        # Remove borders
        header_table.style = 'Table Grid'
        for row in header_table.rows:
            for cell in row.cells:
                tc = cell._element
                tcPr = tc.get_or_add_tcPr()
                tcBorders = OxmlElement('w:tcBorders')
                for edge in ('top', 'left', 'bottom', 'right'):
                    edge_element = OxmlElement(f'w:{edge}')
                    edge_element.set(qn('w:val'), 'none')
                    tcBorders.append(edge_element)
                tcPr.append(tcBorders)
        
        # Left logo
        left_cell = header_table.rows[0].cells[0]
        left_para = left_cell.paragraphs[0]
        left_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if LEFT_LOGO.exists():
            run = left_para.add_run()
            run.add_picture(str(LEFT_LOGO), height=Inches(0.95))  # 24mm ≈ 0.95 inches
        
        # Right logo
        right_cell = header_table.rows[0].cells[1]
        right_para = right_cell.paragraphs[0]
        right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if RIGHT_LOGO.exists():
            run = right_para.add_run()
            run.add_picture(str(RIGHT_LOGO), height=Inches(0.95))  # 24mm ≈ 0.95 inches
        
        # Add spacing after header
        header.add_paragraph()
    
    def add_formatted_text(self, doc, text, font_size=9, bold=False, color=DARK_GRAY_RGB, space_after=4):
        """Add formatted paragraph with support for inline bold"""
        p = doc.add_paragraph()
        
        # Parse text for <BOLD> tags
        parts = re.split(r'(<BOLD>.*?</BOLD>)', text)
        
        for part in parts:
            if part.startswith('<BOLD>') and part.endswith('</BOLD>'):
                # Bold text
                content = part.replace('<BOLD>', '').replace('</BOLD>', '')
                run = p.add_run(content)
                run.font.bold = True
                run.font.size = Pt(font_size)
                run.font.color.rgb = RGBColor(*color)
            elif part:
                # Regular text
                run = p.add_run(part)
                run.font.bold = bold
                run.font.size = Pt(font_size)
                run.font.color.rgb = RGBColor(*color)
        
        # Set paragraph spacing
        p_format = p.paragraph_format
        p_format.space_after = Pt(space_after)
        
        return p
    
    def markdown_to_docx(self, markdown_text):
        """Convert markdown to DOCX matching PDF format"""
        doc = Document()
        
        # Add header logos to every page
        self.add_header_logos(doc)
        
        # Adjust top margin to accommodate header
        section = doc.sections[0]
        section.top_margin = Inches(1.6)  # 40mm ≈ 1.6 inches
        section.left_margin = Inches(0.47)  # 12mm ≈ 0.47 inches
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
            
            # ✅ First line is the NAME - BOLD BLACK (14pt)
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
            
            # ✅ Experience line - BOLD BLACK (11pt)
            if line.startswith('Experience:'):
                exp_text = self.clean_text(line)
                p = doc.add_paragraph()
                run = p.add_run(exp_text)
                run.font.bold = True
                run.font.size = Pt(11)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(2)
                i += 1
                continue
            
            # ✅ Education line - BOLD BLACK (11pt)
            if line.startswith('Education:'):
                edu_text = self.clean_text(line)
                p = doc.add_paragraph()
                run = p.add_run(edu_text)
                run.font.bold = True
                run.font.size = Pt(11)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(10)  # Extra space before SUMMARY
                i += 1
                continue
            
            # ✅ Section headers (SUMMARY, TECHNICAL SKILLS, EXPERIENCE, PROJECTS, ACHIEVEMENTS) - BOLD BLACK (12pt)
            if line.isupper() and line.endswith(':'):
                header_text = self.clean_text(line.replace(':', ''))
                p = doc.add_paragraph()
                run = p.add_run(f"{header_text.upper()}:")
                run.font.bold = True
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.space_before = Pt(12)
                
                # Track sections
                if 'EXPERIENCE' in line.upper():
                    in_experience_section = True
                    just_finished_company = False
                elif any(section in line.upper() for section in ['PROJECTS', 'ACHIEVEMENTS', 'CERTIFICATIONS']):
                    in_experience_section = False
                    just_finished_company = False
                
                i += 1
                continue
            
            # Detect section headers with emojis or ##
            if any(e in line for e in ['💼', '📅', '🎓']) or line.startswith('##'):
                header = line
                for e in ['💼', '📅', '🎓', '#']:
                    header = header.replace(e, '')
                header_text = self.clean_text(header)
                p = doc.add_paragraph()
                run = p.add_run(header_text)
                run.font.bold = True
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(*BLACK_RGB)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.space_before = Pt(12)
                i += 1
                continue
            
            # ✅ Company entries in EXPERIENCE section
            if in_experience_section and line.startswith('**Company:'):
                if just_finished_company:
                    # Extra space between companies
                    doc.add_paragraph().paragraph_format.space_after = Pt(10)
                
                cleaned_line = self.clean_text(line)
                self.add_formatted_text(doc, cleaned_line, font_size=9, color=DARK_GRAY_RGB, space_after=4)
                just_finished_company = False
                i += 1
                continue
            
            if in_experience_section and line.startswith('**Designation:'):
                cleaned_line = self.clean_text(line)
                self.add_formatted_text(doc, cleaned_line, font_size=9, color=DARK_GRAY_RGB, space_after=4)
                i += 1
                continue
            
            if in_experience_section and (line.startswith('**Duration:') or line.startswith('**Technologies Used:')):
                cleaned_line = self.clean_text(line)
                self.add_formatted_text(doc, cleaned_line, font_size=9, color=DARK_GRAY_RGB, space_after=4)
                i += 1
                continue
            
            # After RESPONSIBILITIES, mark company as finished
            if in_experience_section and line.startswith('•'):
                cleaned_line = self.clean_text(line)
                self.add_formatted_text(doc, cleaned_line, font_size=9, color=DARK_GRAY_RGB, space_after=4)
                
                # Check if next non-empty line is a new company
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith('**Company:'):
                    just_finished_company = True
                
                i += 1
                continue
            
            # Body text - Dark Gray (9pt)
            cleaned_line = self.clean_text(line)
            self.add_formatted_text(doc, cleaned_line, font_size=9, color=DARK_GRAY_RGB, space_after=4)
            i += 1
        
        return doc
    
    def generate_docx(self, markdown_text, output_filename=None, candidate_name=None):
        """Generate DOCX file from markdown"""
        if not output_filename:
            output_filename = "Candidate_Dossier.docx"
        
        output_path = self.output_dir / output_filename
        
        doc = self.markdown_to_docx(markdown_text)
        doc.save(str(output_path))
        
        return str(output_path)


def create_docx(markdown_text, output_filename=None, candidate_name=None):
    """Convenience function to create DOCX"""
    generator = DOCXGenerator()
    return generator.generate_docx(markdown_text, output_filename, candidate_name)