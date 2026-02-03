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
JIO_ORANGE = colors.HexColor("#E1A240")
DARK_GRAY = colors.HexColor("#2C2C2C")
BLACK = colors.black  # ✅ Using BLACK for headers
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
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            leading=22,
            textColor=BLACK,  # ✅ Changed from JIO_ORANGE to BLACK
            spaceAfter=14,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=13,
            leading=16,
            textColor=BLACK,  # ✅ Changed from JIO_ORANGE to BLACK
            spaceAfter=8,
            spaceBefore=14,
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=9,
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
        # Remove only these decorative bullets
        for ch in ['■', '◆', '▪', '▸', '→', '➔']:
            text = text.replace(ch, '')

        while '  ' in text:
            text = text.replace('  ', ' ')

        return text.strip()

    # =========================
    # Header (LOGOS LEFT / RIGHT) - COMPACT VERSION
    # =========================
    def build_header(self):
        # A4 width = 210mm, with 12mm margins on each side = 186mm usable width
        usable_width = 186 * mm
        
        # ✅ COMPACT LOGO SIZES
        if LEFT_LOGO.exists():
            left = Image(str(LEFT_LOGO), width=42 * mm, height=10 * mm)
        else:
            left = ""
        
        if RIGHT_LOGO.exists():
            right = Image(str(RIGHT_LOGO), width=24 * mm, height=11 * mm)
        else:
            right = ""

        # Calculate column widths to use full usable width
        left_col_width = usable_width - (24 * mm)
        right_col_width = 24 * mm
        
        header_table = Table(
            [[left, right]],
            colWidths=[left_col_width, right_col_width]
        )

        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))

        return header_table

    # =========================
    # Markdown → PDF
    # =========================
    def markdown_to_elements(self, markdown_text):
        elements = []

        # ✅ ADD HEADER
        elements.append(self.build_header())
        elements.append(Spacer(1, 6))

        lines = markdown_text.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            if not line:
                i += 1
                continue

            # Title
            if line.startswith('📄') or (line.startswith('#') and '📄' in line):
                title = self.clean_text_for_pdf(line.replace('📄', '').replace('#', ''))
                elements.append(Paragraph(title, self.styles['CustomTitle']))
                elements.append(Spacer(1, 6))
                i += 1
                continue

            # Section headers
            if any(e in line for e in ['💼', '📅', '🎓']) or line.startswith('##'):
                header = line
                for e in ['💼', '📅', '🎓', '#']:
                    header = header.replace(e, '')
                elements.append(Paragraph(self.clean_text_for_pdf(header), self.styles['SectionHeader']))
                elements.append(Spacer(1, 6))
                i += 1
                continue

            # FORCE uppercase headers
            if line.isupper() and line.endswith(':'):
                elements.append(Paragraph(
                    self.clean_text_for_pdf(line.replace(':', '')),
                    self.styles['SectionHeader']
                ))
                elements.append(Spacer(1, 6))
                i += 1
                continue

            # Body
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
            topMargin=12 * mm,
            bottomMargin=12 * mm
        )

        doc.build(self.markdown_to_elements(markdown_text))
        return str(output_path)


def create_pdf(markdown_text, output_filename=None, candidate_name=None):
    return PDFGenerator().generate_pdf(markdown_text, output_filename, candidate_name)