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
from config import OUTPUT_DIR

# Jio Branding Colors
JIO_ORANGE_RGB = (225, 162, 64)
DARK_GRAY_RGB = (44, 44, 44)
MID_GRAY_RGB = (107, 114, 128)

# Logo path
LOGO_PATH = Path(__file__).parent / "jio_logo.png"


class DOCXGenerator:
    
    def __init__(self):
        self.output_dir = OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True)
    
    def set_cell_border(self, cell, **kwargs):
        """
        Set cell borders
        """
        tc = cell._element
        tcPr = tc.get_or_add_tcPr()
        
        # Create border elements
        tcBorders = OxmlElement('w:tcBorders')
        for edge in ('top', 'left', 'bottom', 'right'):
            edge_element = OxmlElement(f'w:{edge}')
            edge_element.set(qn('w:val'), 'single')
            edge_element.set(qn('w:sz'), '4')
            edge_element.set(qn('w:space'), '0')
            edge_element.set(qn('w:color'), 'E1E4E8')
            tcBorders.append(edge_element)
        
        tcPr.append(tcBorders)
    
    def parse_markdown_table(self, table_text):
        """Parse markdown table into rows"""
        lines = table_text.strip().split('\n')
        rows = []
        for line in lines:
            if '---' in line:
                continue
            cells = [cell.strip() for cell in line.split('|')]
            cells = [c for c in cells if c]
            if cells:
                rows.append(cells)
        return rows
    
    def clean_text(self, text):
        """Clean text for DOCX"""
        if not isinstance(text, str):
            return str(text)
        
        # Remove markdown bold
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        
        # Remove special characters
        text = text.replace('■', '')
        text = text.replace('●', '')
        text = text.replace('•', '')
        text = text.replace('◆', '')
        text = text.replace('▪', '')
        text = text.replace('▸', '')
        
        # Clean up spaces
        while '  ' in text:
            text = text.replace('  ', ' ')
        
        return text.strip()
    
    def add_logo(self, doc):
        """Add Jio logo to document"""
        if LOGO_PATH.exists():
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run()
            run.add_picture(str(LOGO_PATH), width=Inches(6))
            doc.add_paragraph()  # Spacing
    
    def add_title(self, doc, title_text):
        """Add main title"""
        title = doc.add_heading(title_text, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title.runs[0]
        title_run.font.color.rgb = RGBColor(*JIO_ORANGE_RGB)
        title_run.font.size = Pt(18)
        title_run.font.bold = True
        doc.add_paragraph()  # Spacing
    
    def add_section_header(self, doc, header_text):
        """Add section header"""
        header = doc.add_heading(header_text, level=1)
        header_run = header.runs[0]
        header_run.font.color.rgb = RGBColor(*JIO_ORANGE_RGB)
        header_run.font.size = Pt(14)
        header_run.font.bold = True
    
    def add_table(self, doc, table_data):
        """Add formatted table to document"""
        if not table_data:
            return
        
        num_rows = len(table_data)
        num_cols = len(table_data[0])
        
        table = doc.add_table(rows=num_rows, cols=num_cols)
        table.style = 'Light Grid Accent 1'
        
        # Format cells
        for i, row in enumerate(table_data):
            for j, cell_text in enumerate(row):
                cell = table.rows[i].cells[j]
                cell.text = self.clean_text(cell_text)
                
                # Header row formatting
                if i == 0:
                    cell.paragraphs[0].runs[0].font.bold = True
                    cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
                    cell.paragraphs[0].runs[0].font.size = Pt(10)
                    
                    # Orange background for header
                    shading_elm = OxmlElement('w:shd')
                    shading_elm.set(qn('w:fill'), 'E1A240')
                    cell._element.get_or_add_tcPr().append(shading_elm)
                else:
                    # Body rows
                    cell.paragraphs[0].runs[0].font.size = Pt(9)
                    cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(*DARK_GRAY_RGB)
                
                # Set borders
                self.set_cell_border(cell)
        
        doc.add_paragraph()  # Spacing after table
    
    def markdown_to_docx(self, markdown_text):
        """Convert markdown to DOCX"""
        doc = Document()
        
        # Add logo
        self.add_logo(doc)
        
        lines = markdown_text.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            if not line:
                i += 1
                continue
            
            # Title
            if line.startswith('📄') or (line.startswith('#') and '📄' in line):
                title = line.replace('📄', '').replace('#', '').strip()
                title = self.clean_text(title)
                self.add_title(doc, title)
                i += 1
                continue
            
            # Section Headers
            if any(e in line for e in ['💼', '📅', '🎓']) or line.startswith('##'):
                header = line
                for e in ['💼', '📅', '🎓', '#']:
                    header = header.replace(e, '')
                header = self.clean_text(header)
                self.add_section_header(doc, header.strip())
                i += 1
                continue
            
            # Tables
            if line.startswith('|'):
                table_lines = []
                while i < len(lines) and (lines[i].strip().startswith('|') or '---' in lines[i]):
                    table_lines.append(lines[i])
                    i += 1
                
                table_data = self.parse_markdown_table('\n'.join(table_lines))
                if table_data:
                    self.add_table(doc, table_data)
                continue
            
            # Regular paragraph
            line = self.clean_text(line)
            p = doc.add_paragraph(line)
            p.runs[0].font.size = Pt(10)
            p.runs[0].font.color.rgb = RGBColor(*DARK_GRAY_RGB)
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

 