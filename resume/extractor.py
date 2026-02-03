import json
import re
from datetime import datetime
from openai import OpenAI
from pathlib import Path
import PyPDF2
import docx
import time

from config import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    MAX_RETRIES,
    RETRY_DELAY
)
from prompts import EXTRACTION_SYSTEM_PROMPT


# =====================================================
# DATE CONSTANTS FOR EXPERIENCE CALCULATION
# =====================================================

MONTHS = {
    "JAN": 1, "JANUARY": 1,
    "FEB": 2, "FEBRUARY": 2,
    "MAR": 3, "MARCH": 3,
    "APR": 4, "APRIL": 4,
    "MAY": 5,
    "JUN": 6, "JUNE": 6,
    "JUL": 7, "JULY": 7,
    "AUG": 8, "AUGUST": 8,
    "SEP": 9, "SEPT": 9, "SEPTEMBER": 9,
    "OCT": 10, "OCTOBER": 10,
    "NOV": 11, "NOVEMBER": 11,
    "DEC": 12, "DECEMBER": 12
}

def parse_date(token):
    """Parse date string to datetime object"""
    token = token.strip().upper()
    
    if token in ["PRESENT", "CURRENT", "NOW"]:
        return datetime.today()
    
    # Try to extract month and year using regex
    match = re.match(r"([A-Z]{3,})\s*(\d{2,4})", token)
    if not match:
        raise ValueError(f"Invalid date format: {token}")
    
    month_str = match.group(1)
    year_str = match.group(2)
    
    if month_str not in MONTHS:
        raise ValueError(f"Invalid month: {month_str}")
    
    month = MONTHS[month_str]
    
    # Handle 2-digit years (assume 20XX)
    if len(year_str) == 2:
        year = int("20" + year_str)
    else:
        year = int(year_str)
    
    return datetime(year, month, 1)


def calculate_experience_months(roles):
    """Calculate total work experience in months"""
    total_months = 0

    for role in roles:
        if not isinstance(role, dict):
            continue
        
        duration = role.get("duration", "")
        
        if not duration or not isinstance(duration, str):
            continue
        
        # Clean the duration string
        duration_clean = duration.replace("'", "").replace("'", "").replace("'", "").replace("'", "")
        duration_clean = duration_clean.replace("–", "-").replace("—", "-")
        duration_clean = duration_clean.strip()
        
        match = re.match(r"([A-Z]{3,}\s*\d{2,4})\s*[-–—]\s*(.+)", duration_clean.upper())
        if not match:
            continue

        try:
            start = parse_date(match.group(1))
            end = parse_date(match.group(2))
            months = (end.year - start.year) * 12 + (end.month - start.month)
            total_months += months
        except Exception as e:
            print(f"Warning: Could not calculate experience for duration '{duration}': {e}")
            continue

    return total_months


def format_experience(months):
    """Format months as 'X years Y months'"""
    years = months // 12
    rem_months = months % 12
    if rem_months == 0:
        return f"{years} years"
    return f"{years} years {rem_months} months"


# =====================================================
# MAIN EXTRACTOR CLASS
# =====================================================

class ResumeExtractor:
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set")
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL
    
    def validate_resume_content(self, text):
        """Validate if the extracted text looks like a resume"""
        if not text or len(text.strip()) < 100:
            return False, "❌ Document appears to be empty or too short."
        
        text_lower = text.lower()
        
        # Define resume indicators
        resume_indicators = {
            'experience': ['experience', 'work history', 'employment', 'responsibilities', 'role'],
            'education': ['education', 'degree', 'university', 'college', 'bachelor', 'master'],
            'skills': ['skills', 'expertise', 'proficient', 'technologies', 'tools']
        }
        
        found_categories = {}
        
        for category, keywords in resume_indicators.items():
            if any(keyword in text_lower for keyword in keywords):
                found_categories[category] = True
        
        # Need at least 2 out of 3 categories
        if len(found_categories) < 2:
            return False, "❌ This document doesn't appear to be a resume."
        
        return True, ""
    
    def extract_text_from_pdf(self, file_path):
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF extraction error: {str(e)}")
    
    def extract_text_from_docx(self, file_path):
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"DOCX extraction error: {str(e)}")
    
    def extract_text(self, file_path):
        ext = Path(file_path).suffix.lower()
        if ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif ext in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported format: {ext}")
    
    def call_openai_api(self, resume_text, retry_count=0):
        try:
            prompt = f"""Extract this resume into JSON format following the structure in the system prompt.

⚠️ CRITICAL INSTRUCTIONS:
1. The candidate's NAME is MANDATORY - look at the VERY TOP of the resume (first 1-3 lines in large/bold text). ALWAYS extract it.
2. For RESPONSIBILITIES: Extract EVERY SINGLE responsibility point for each job role. Do NOT limit to 3-10 points. Include ALL points even if there are 15+ responsibilities per role.
3. Extract PROJECTS section if present in the resume (look for "Projects", "Key Projects", etc.)
4. Extract ACHIEVEMENTS/CERTIFICATIONS section if present (look for "Achievements", "Awards", "Certifications", etc.)

Resume:
{resume_text}

Return complete JSON with all required fields: name, total_experience, education, summary, technical_skills, experience, projects, achievements.

CRITICAL REMINDERS:
- The "name" field must NEVER be empty - extract the person's name from the top of the resume
- For "responsibilities" array in each experience entry: Include EVERY responsibility point, not just a summary
- For "projects" array: Extract all project descriptions if a Projects section exists
- For "achievements" array: Extract all achievements/certifications if such a section exists
- Use "Not mentioned" for missing data (except name which is mandatory)
- Use empty array [] if projects or achievements sections don't exist
- Return ONLY valid JSON, no markdown backticks"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
                response_format={"type": "json_object"}
            )
            
            text = response.choices[0].message.content.strip()
            
            # Clean markdown code blocks if present
            if text.startswith('```'):
                lines = text.split('\n')
                if lines[0].startswith('```'):
                    lines = lines[1:]
                if lines and lines[-1] == '```':
                    lines = lines[:-1]
                text = '\n'.join(lines).strip()
            
            data = json.loads(text)
            
            # Ensure projects and achievements fields exist
            if 'projects' not in data:
                data['projects'] = []
            if 'achievements' not in data:
                data['achievements'] = []
            
            return data
            
        except json.JSONDecodeError as e:
            print(f"JSON error: {str(e)}")
            
            if retry_count < MAX_RETRIES:
                wait = RETRY_DELAY * (retry_count + 1)
                print(f"Retry {retry_count + 1}/{MAX_RETRIES} in {wait}s...")
                time.sleep(wait)
                return self.call_openai_api(resume_text, retry_count + 1)
            raise Exception(f"JSON parse failed after {MAX_RETRIES} attempts")
            
        except Exception as e:
            print(f"API error: {str(e)}")
            if retry_count < MAX_RETRIES:
                wait = RETRY_DELAY * (retry_count + 1)
                print(f"Retry {retry_count + 1}/{MAX_RETRIES} in {wait}s...")
                time.sleep(wait)
                return self.call_openai_api(resume_text, retry_count + 1)
            raise Exception(f"API failed after {MAX_RETRIES} attempts: {str(e)}")
    
    def validate_extracted_data(self, data):
        """Validate structure of extracted data"""
        required = ['name', 'total_experience', 'education', 'summary', 'technical_skills', 'experience']
        for field in required:
            if field not in data:
                raise ValueError(f"Missing field: {field}")
        
        if not isinstance(data['summary'], list):
            raise ValueError("summary must be array")
        
        if not isinstance(data['technical_skills'], dict):
            raise ValueError("technical_skills must be dict")
        
        if not isinstance(data['experience'], list):
            raise ValueError("experience must be array")
        
        # Check name with debug info
        name = data.get('name', '')
        print(f"\n🔍 DEBUG - Extracted name: '{name}'")
        
        if not name or len(name.strip()) == 0:
            print(f"❌ Name is empty or whitespace only")
            raise ValueError("Missing candidate name - name field is empty")
        
        if name.lower() in ['not mentioned', 'not provided', 'n/a', 'na', 'unknown', 'candidate name']:
            print(f"❌ Name has placeholder value: '{name}'")
            raise ValueError(f"Missing candidate name - extracted placeholder: '{name}'")
        
        print(f"✅ Name validation passed: '{name}'")
        
        # Check education (less strict - just warn)
        education = data.get('education', '')
        if not education or 'not mentioned' in education.lower():
            print(f"⚠️  Warning: Education info may be incomplete: '{education}' (continuing anyway)")
        else:
            print(f"✅ Education found: '{education}'")
        
        # Debug: Show responsibility counts for each role
        for i, role in enumerate(data.get('experience', [])):
            resp_count = len(role.get('responsibilities', []))
            company = role.get('company', 'Unknown')
            print(f"📊 {company}: {resp_count} responsibilities extracted")
        
        # Debug: Show projects and achievements counts
        projects_count = len(data.get('projects', []))
        achievements_count = len(data.get('achievements', []))
        
        if projects_count > 0:
            print(f"✅ Projects found: {projects_count} items")
        else:
            print(f"ℹ️  No projects section found")
        
        if achievements_count > 0:
            print(f"✅ Achievements found: {achievements_count} items")
        else:
            print(f"ℹ️  No achievements section found")
        
        print("✅ Data validation passed")
        return True

    def extract_resume_data(self, file_path):
        try:
            print(f"Extracting text from: {file_path}")
            text = self.extract_text(file_path)

            # Validate resume content
            print("\nValidating resume content...")
            is_valid, error_msg = self.validate_resume_content(text)
            
            if not is_valid:
                raise ValueError(error_msg)
            
            print(f"✅ Document validated as a resume")

            print("\nCalling OpenAI API to extract ALL content...")
            data = self.call_openai_api(text)

            print("\nValidating extracted data...")
            self.validate_extracted_data(data)

            # Calculate total experience if not present or incorrect
            if data.get('experience'):
                try:
                    print("\nCalculating total experience...")
                    months = calculate_experience_months(data['experience'])
                    calculated_exp = format_experience(months)
                    data["total_experience"] = calculated_exp
                    print(f"✓ Total experience: {calculated_exp}")
                except Exception as e:
                    print(f"⚠️  Warning: Could not calculate total experience: {e}")

            print("\n✅ EXTRACTION COMPLETE!")
            return data

        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            raise Exception(f"Extraction failed: {str(e)}")


def extract_from_file(file_path):
    return ResumeExtractor().extract_resume_data(file_path)


def extract_from_uploaded_file(uploaded_file, temp_dir):
    temp_path = Path(temp_dir) / uploaded_file.name
    with open(temp_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())
    try:
        return ResumeExtractor().extract_resume_data(str(temp_path))
    finally:
        if temp_path.exists():
            temp_path.unlink()


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
        result = extract_from_file(sys.argv[1])
        print("\n" + "="*60)
        print("FINAL JSON OUTPUT")
        print("="*60)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python extractor_final_with_achievements.py <resume_file>")