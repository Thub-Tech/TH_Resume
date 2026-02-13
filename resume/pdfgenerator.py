from pathlib import Path
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, Image
)
from config import OUTPUT_DIR

# =========================
# Branding & Colors
# =========================
JIO_ORANGE = colors.HexColor("#242AD8")
DARK_GRAY = colors.HexColor("#2C2C2C")
BLACK = colors.black  # ✅ BLACK for headers and info
LIGHT_GRAY = colors.HexColor("#F4F6F8")
BORDER_GRAY = colors.HexColor("#E1E4E8")
WHITE = colors.white

# =========================
# Header Logos
# =========================
LEFT_LOGO = Path(__file__).parent / "TH_LOGO.png"      # Get Ahead Stay Ahead
RIGHT_LOGO = Path(__file__).parent / "TH_Great.png"    # Great Place To Work


class PDFGenerator:

    def __init__(self):
        self.output_dir = OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    # =========================
    # Typography
    # =========================
    def _setup_custom_styles(self):
        # ✅ Name style - BOLD BLACK (14pt like reference)
        self.styles.add(ParagraphStyle(
            name='NameStyle',
            parent=self.styles['Heading1'],
            fontSize=14,
            leading=18,
            textColor=BLACK,
            spaceAfter=4,
            spaceBefore=8,
            fontName='Helvetica-Bold'
        ))

        # ✅ Experience/Education lines - BOLD BLACK (11pt)
        self.styles.add(ParagraphStyle(
            name='InfoLine',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=14,
            textColor=BLACK,
            fontName='Helvetica-Bold',
            spaceAfter=2
        ))

        # ✅ Section headers - BOLD BLACK (12pt)
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            leading=15,
            textColor=BLACK,
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        # Regular body text - Dark Gray
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=12,
            textColor=DARK_GRAY
        ))

    # =========================
    # Text Cleaner
    # =========================
    def clean_text_for_pdf(self, text):
        if not isinstance(text, str):
            return str(text)

        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)

        for br in ['<br/>', '<br>', '<br />', '<BR/>', '<BR>', '<BR />']:
            text = text.replace(br, ' ')

        # ✅ Keep bullet points (•) - don't remove them
        for ch in ['■', '◆', '▪', '▸', '→', '➔']:
            text = text.replace(ch, '')

        while '  ' in text:
            text = text.replace('  ', ' ')

        return text.strip()

    # =========================
    # Header (LOGOS LEFT / RIGHT) - WITH PROPER ASPECT RATIOS
    # =========================
    def build_header(self):
        usable_width = 186 * mm
        
        if LEFT_LOGO.exists():
            # Left logo: height 18mm, width calculated to preserve 0.75 aspect ratio
            logo_height = 24 * mm
            logo_width = logo_height * 0.75  # Preserves aspect ratio (519x693 pixels = 0.75)
            left = Image(str(LEFT_LOGO), width=logo_width, height=logo_height)
        else:
            left = ""

        if RIGHT_LOGO.exists():
            # Right logo: height 18mm, width calculated to preserve 0.55 aspect ratio
            logo_height = 24 * mm
            logo_width = logo_height * 0.55  # Preserves aspect ratio (78x142 pixels = 0.55)
            right = Image(str(RIGHT_LOGO), width=logo_width, height=logo_height)
        else:
            right = ""

        # Calculate column widths dynamically
        right_col_width = 24 * mm * 0.55 if RIGHT_LOGO.exists() else 10 * mm
        left_col_width = usable_width - right_col_width

        header_table = Table(
            [[left, right]],
            colWidths=[left_col_width, right_col_width]
        )

        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # Changed to TOP alignment
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),  # Increased padding
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))

        return header_table

    # =========================
    # Page Template (Header on Every Page)
    # =========================
    def add_page_header(self, canvas, doc):
        """Draw header on every page"""
        canvas.saveState()

        # Get page dimensions
        page_width, page_height = A4

        # Logo dimensions (same as build_header)
        left_logo_height = 24 * mm
        left_logo_width = left_logo_height * 0.75
        right_logo_height = 24 * mm
        right_logo_width = right_logo_height * 0.55

        # Margins
        left_margin = 12 * mm
        right_margin = 12 * mm
        top_margin = 12 * mm

        # Draw left logo
        if LEFT_LOGO.exists():
            canvas.drawImage(
                str(LEFT_LOGO),
                left_margin,  # x position
                page_height - top_margin - left_logo_height,  # y position
                width=left_logo_width,
                height=left_logo_height,
                preserveAspectRatio=True,
                mask='auto'  # ✅ Enable transparency/alpha channel support
            )

        # Draw right logo
        if RIGHT_LOGO.exists():
            canvas.drawImage(
                str(RIGHT_LOGO),
                page_width - right_margin - right_logo_width,  # x position
                page_height - top_margin - right_logo_height,  # y position
                width=right_logo_width,
                height=right_logo_height,
                preserveAspectRatio=True,
                mask='auto'  # ✅ Enable transparency/alpha channel support
            )

        canvas.restoreState()

    # =========================
    # Markdown → PDF
    # =========================
    def markdown_to_elements(self, markdown_text):
        elements = []

        # Header now added via page template (onFirstPage/onLaterPages)
        # No need to add header here anymore - it will appear on every page automatically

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

            # ✅ First line is the NAME - BOLD BLACK
            if is_first_line and not line.startswith('Experience:') and not line.startswith('Education:'):
                name = self.clean_text_for_pdf(line.replace('📄', '').replace('#', ''))
                elements.append(Paragraph(f"<b>{name}</b>", self.styles['NameStyle']))
                elements.append(Spacer(1, 2))
                is_first_line = False
                i += 1
                continue

            # ✅ Experience line - BOLD BLACK
            if line.startswith('Experience:'):
                exp_text = self.clean_text_for_pdf(line)
                elements.append(Paragraph(f"<b>{exp_text}</b>", self.styles['InfoLine']))
                elements.append(Spacer(1, 2))
                i += 1
                continue

            # ✅ Education line - BOLD BLACK
            if line.startswith('Education:'):
                edu_text = self.clean_text_for_pdf(line)
                elements.append(Paragraph(f"<b>{edu_text}</b>", self.styles['InfoLine']))
                elements.append(Spacer(1, 10))  # Extra space before SUMMARY
                i += 1
                continue

            # Section headers (SUMMARY, TECHNICAL SKILLS, EXPERIENCE, PROJECTS, ACHIEVEMENTS)
            if line.isupper() and line.endswith(':'):
                header_text = self.clean_text_for_pdf(line.replace(':', ''))
                elements.append(Paragraph(f"<b>{header_text.upper()}:</b>", self.styles['SectionHeader']))
                elements.append(Spacer(1, 6))
                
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
                elements.append(Paragraph(self.clean_text_for_pdf(header), self.styles['SectionHeader']))
                elements.append(Spacer(1, 6))
                i += 1
                continue

            # ✅ Company entries in EXPERIENCE section
            if in_experience_section and line.startswith('**Company:'):
                if just_finished_company:
                    elements.append(Spacer(1, 10))  # Extra space between companies
                
                elements.append(Paragraph(self.clean_text_for_pdf(line), self.styles['CustomBody']))
                elements.append(Spacer(1, 4))
                just_finished_company = False
                i += 1
                continue
            
            if in_experience_section and line.startswith('**Designation:'):
                elements.append(Paragraph(self.clean_text_for_pdf(line), self.styles['CustomBody']))
                elements.append(Spacer(1, 4))
                i += 1
                continue
            
            if in_experience_section and (line.startswith('**Duration:') or line.startswith('**Technologies Used:')):
                elements.append(Paragraph(self.clean_text_for_pdf(line), self.styles['CustomBody']))
                elements.append(Spacer(1, 4))
                i += 1
                continue
            
            # After RESPONSIBILITIES, mark company as finished
            if in_experience_section and line.startswith('•'):
                elements.append(Paragraph(self.clean_text_for_pdf(line), self.styles['CustomBody']))
                elements.append(Spacer(1, 4))
                
                # Check if next non-empty line is a new company
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith('**Company:'):
                    just_finished_company = True
                
                i += 1
                continue

            # Body text
            elements.append(Paragraph(self.clean_text_for_pdf(line), self.styles['CustomBody']))
            elements.append(Spacer(1, 4))
            i += 1

        return elements

    # =========================
    # PDF Build
    # =========================
    def generate_pdf(self, markdown_text, output_filename=None, candidate_name=None):
        if not output_filename:
            output_filename = "Candidate_Dossier.pdf"

        output_path = self.output_dir / output_filename

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=12 * mm,
            leftMargin=12 * mm,
            topMargin=40 * mm,  # ✅ Increased to make space for header (was 12mm)
            bottomMargin=12 * mm
        )

        # ✅ Build with page template that adds header to every page
        doc.build(
            self.markdown_to_elements(markdown_text),
            onFirstPage=self.add_page_header,
            onLaterPages=self.add_page_header
        )
        return str(output_path)


def create_pdf(markdown_text, output_filename=None, candidate_name=None):
    return PDFGenerator().generate_pdf(markdown_text, output_filename, candidate_name)