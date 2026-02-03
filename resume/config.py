import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ============================================
# API CONFIGURATION
# ============================================

# OpenAI API Key
OPENAI_API_KEY = os.getenv("OPEN_API_KEY", "")

# OpenAI Model Configuration
OPENAI_MODEL = "gpt-4o"  # or "gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"

# Token Settings for Different Operations
MAX_TOKENS = 8192  
EXTRACTION_MAX_TOKENS = 8192  # For resume extraction (large JSON output)
FORMATTING_MAX_TOKENS = 8192  # For dossier formatting (large markdown output)
QUESTIONS_MAX_TOKENS = 2000  # For interview questions generation (smaller output)

# Temperature Settings for Different Operations
TEMPERATURE = 0.1  # Default temperature (conservative)
EXTRACTION_TEMPERATURE = 0.1  # For resume extraction 
FORMATTING_TEMPERATURE = 0.1  # For dossier formatting 
QUESTIONS_TEMPERATURE = 0.7  # For question generation 

# ============================================
# INTERVIEW QUESTIONS CONFIGURATION
# ============================================

# Enable/disable interview questions feature
QUESTIONS_ENABLED = True  # Set to False to disable question generation

# Number of interview questions to generate
NUM_INTERVIEW_QUESTIONS = 5

# Question distribution (must sum to NUM_INTERVIEW_QUESTIONS)
QUESTIONS_GENERAL = 2  # General career/education questions
QUESTIONS_PAST_ROLES = 1  # Questions about past organizations
QUESTIONS_CURRENT_ROLE = 2  # Questions about current role

# Fallback behavior
QUESTIONS_USE_FALLBACK = True  # Use fallback questions if API fails

# Question generation response format
QUESTIONS_RESPONSE_FORMAT = "json_object"  # OpenAI format

# ============================================
# FILE PATHS AND DIRECTORIES
# ============================================

# Base directory
BASE_DIR = Path(__file__).parent

# Template directory
TEMPLATE_DIR = BASE_DIR / "templates"

# Temporary directory for uploaded files
TEMP_DIR = BASE_DIR / "temp"

# Output directory (optional - for storing generated files)
OUTPUT_DIR = BASE_DIR / "output"

# Create directories if they don't exist
TEMPLATE_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ============================================
# FILE UPLOAD SETTINGS
# ============================================

# Allowed file extensions
ALLOWED_EXTENSIONS = ['.pdf', '.docx', '.doc']

# Maximum file size (in MB)
MAX_FILE_SIZE_MB = 10

# Maximum file size (in bytes)
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ============================================
# EXTRACTION SETTINGS
# ============================================

# Timeout for API calls (in seconds)
API_TIMEOUT = 120

# Retry attempts for failed API calls
MAX_RETRIES = 3

# Delay between retries (in seconds)
RETRY_DELAY = 2

# Gap detection settings
MIN_GAP_MONTHS = 6  # Minimum gap duration to report (in months)

# ============================================
# DOSSIER TEMPLATE SETTINGS
# ============================================

# Template file name (if using a template file)
TEMPLATE_FILE_NAME = "your_template.docx"

# Full path to template file
TEMPLATE_FILE_PATH = TEMPLATE_DIR / TEMPLATE_FILE_NAME

# ============================================
# PDF GENERATION SETTINGS
# ============================================

# Note: PDF settings (page size, margins, fonts, colors) are configured 
# directly in pdfgenerator.py for precise control over the layout

# PDF Color Theme (Jio Orange)
PDF_PRIMARY_COLOR = "#FF6600"  # Jio Orange for headers
PDF_TEXT_COLOR = "#333333"  # Dark gray for body text
PDF_BORDER_COLOR = "#bdc3c7"  # Light gray for borders
PDF_ALT_ROW_COLOR = "#f8f9fa"  # Very light gray for alternating rows

# PDF Font Settings
PDF_TITLE_FONT_SIZE = 14  # Candidate name
PDF_SECTION_HEADER_FONT_SIZE = 11  # Section headers
PDF_BODY_FONT_SIZE = 8  # Body text
PDF_TABLE_HEADER_FONT_SIZE = 10  # Table headers
PDF_TABLE_BODY_FONT_SIZE = 9  # Table body text

# PDF Font Families
PDF_TITLE_FONT = "Times-Bold"  # Candidate name font
PDF_HEADER_FONT = "Times-Bold"  # Section header font
PDF_BODY_FONT = "Helvetica"  # Body text font
PDF_TABLE_HEADER_FONT = "Times-Bold"  # Table header font
PDF_TABLE_BODY_FONT = "Times-Roman"  # Table body font

# ============================================
# EDUCATION TIER CLASSIFICATION
# ============================================

# Tier 1 Institutions (Premium/Top-tier)
TIER_1_INSTITUTIONS = [
    # IITs
    "IIT", "Indian Institute of Technology",
    # IIMs
    "IIM", "Indian Institute of Management",
    # Other premier institutions
    "ISB", "Indian School of Business",
    "XLRI", "Xavier Labour Relations Institute",
    # International top universities
    "Harvard", "Stanford", "MIT", "Oxford", "Cambridge",
    "Yale", "Princeton", "Columbia", "UCL", "Imperial",
    # Professional qualifications
    "CFA Institute", "Chartered Financial Analyst",
    "ICAI", "Institute of Chartered Accountants",
]

# Tier 2 Institutions (Good quality)
TIER_2_INSTITUTIONS = [
    "NIT", "National Institute of Technology",
    "BITS", "Birla Institute of Technology",
    "Delhi University", "DU",
    "Mumbai University",
    "Anna University",
    "VIT", "Vellore Institute of Technology",
]

# Tier 3 / Other - All remaining institutions

# ============================================
# INDUSTRY CLASSIFICATIONS
# ============================================

INDUSTRY_TYPES = [
    "Banking",
    "NBFC",
    "Financial Services",
    "Technology",
    "Consulting",
    "Healthcare",
    "Manufacturing",
    "Retail",
    "E-commerce",
    "Education",
    "Insurance",
    "Real Estate",
    "Telecommunications",
    "Pharmaceuticals",
    "Automotive",
    "Energy",
    "Media & Entertainment",
    "Other"
]

# ============================================
# ORGANIZATION SIZE CLASSIFICATIONS
# ============================================

ORGANIZATION_SIZES = {
    "large": "Large, established market leader",
    "mid-size": "Mid-size company",
    "small": "Small company / Boutique firm",
    "startup": "Startup"
}

# ============================================
# DEFAULT VALUES FOR MISSING DATA
# ============================================

DEFAULT_MISSING_VALUE = "Not mentioned in resume"
DEFAULT_ACHIEVEMENT = "Not explicitly mentioned in the resume."
DEFAULT_REGULATORY_ISSUES = "No readily available public information suggests major issues during tenure."

# ============================================
# LOGGING CONFIGURATION
# ============================================

# Enable/disable logging
ENABLE_LOGGING = True

# Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = "INFO"

# Log file path
LOG_FILE = BASE_DIR / "app.log"

# ============================================
# STREAMLIT UI CONFIGURATION
# ============================================

# App title
APP_TITLE = "Resume to Dossier Converter"

# App description
APP_DESCRIPTION = "Transform any resume format into a professional candidate dossier"

# Theme colors
PRIMARY_COLOR = "#FF6600"  # Jio Orange
SECONDARY_COLOR = "#ff7f0e"
SUCCESS_COLOR = "#28a745"
ERROR_COLOR = "#dc3545"

# ============================================
# VALIDATION FUNCTIONS
# ============================================

def validate_api_key():
    """Validate that API key is set"""
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is not set. "
            "Please set it in your environment variables or in .env file"
        )
    return True


def validate_file_size(file_size_bytes):
    """Validate uploaded file size"""
    return file_size_bytes <= MAX_FILE_SIZE_BYTES


def validate_file_extension(filename):
    """Validate file extension"""
    file_ext = Path(filename).suffix.lower()
    return file_ext in ALLOWED_EXTENSIONS


# ============================================
# HELPER FUNCTIONS
# ============================================

def get_temp_filepath(filename):
    """Get temporary file path for uploaded file"""
    return TEMP_DIR / filename


def get_output_filepath(filename):
    """Get output file path for generated PDF"""
    return OUTPUT_DIR / filename


def cleanup_temp_files():
    """Clean up temporary files"""
    try:
        for file in TEMP_DIR.glob("*"):
            if file.is_file():
                file.unlink()
    except Exception as e:
        print(f"Error cleaning up temp files: {e}")


def get_api_config(operation="extraction"):
    """
    Get API configuration for specific operation
    
    Args:
        operation: Type of operation - 'extraction', 'formatting', or 'questions'
        
    Returns:
        dict: Configuration with model, temperature, and max_tokens
    """
    configs = {
        "extraction": {
            "model": OPENAI_MODEL,
            "temperature": EXTRACTION_TEMPERATURE,
            "max_tokens": EXTRACTION_MAX_TOKENS
        },
        "formatting": {
            "model": OPENAI_MODEL,
            "temperature": FORMATTING_TEMPERATURE,
            "max_tokens": FORMATTING_MAX_TOKENS
        },
        "questions": {
            "model": OPENAI_MODEL,
            "temperature": QUESTIONS_TEMPERATURE,
            "max_tokens": QUESTIONS_MAX_TOKENS
        }
    }
    
    return configs.get(operation, configs["extraction"])


def get_question_config():
    """
    Get interview questions configuration
    
    Returns:
        dict: Questions configuration
    """
    return {
        "enabled": QUESTIONS_ENABLED,
        "total": NUM_INTERVIEW_QUESTIONS,
        "distribution": {
            "general": QUESTIONS_GENERAL,
            "past_roles": QUESTIONS_PAST_ROLES,
            "current_role": QUESTIONS_CURRENT_ROLE
        },
        "use_fallback": QUESTIONS_USE_FALLBACK,
        "temperature": QUESTIONS_TEMPERATURE,
        "max_tokens": QUESTIONS_MAX_TOKENS
    }


# ============================================
# INITIALIZATION
# ============================================

def initialize():
    """Initialize configuration on import"""
    # Create necessary directories
    TEMPLATE_DIR.mkdir(exist_ok=True)
    TEMP_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    # Validate API key
    try:
        validate_api_key()
        print("✅ OpenAI API key validated")
    except ValueError as e:
        print(f"⚠️  Warning: {e}")
    
    # Print configuration summary
    print("\n" + "="*60)
    print("CONFIGURATION SUMMARY")
    print("="*60)
    print(f"OpenAI Model: {OPENAI_MODEL}")
    print(f"Extraction Temperature: {EXTRACTION_TEMPERATURE}")
    print(f"Formatting Temperature: {FORMATTING_TEMPERATURE}")
    print(f"Questions Temperature: {QUESTIONS_TEMPERATURE}")
    print(f"Interview Questions: {'Enabled' if QUESTIONS_ENABLED else 'Disabled'}")
    print(f"Question Count: {NUM_INTERVIEW_QUESTIONS} ({QUESTIONS_GENERAL} general + {QUESTIONS_PAST_ROLES} past + {QUESTIONS_CURRENT_ROLE} current)")
    print(f"Gap Detection: {MIN_GAP_MONTHS}+ months")
    print(f"PDF Theme: Jio Orange ({PDF_PRIMARY_COLOR})")
    print("="*60 + "\n")
    
    return True


# Run initialization
initialize()