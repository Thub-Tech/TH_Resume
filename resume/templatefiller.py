import json
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL, MAX_TOKENS, TEMPERATURE, MAX_RETRIES, RETRY_DELAY
from prompts import FILLING_SYSTEM_PROMPT
import time


class TemplateFiller:
    """Class to handle template filling and formatting"""
    
    def __init__(self):
        """Initialize the template filler with OpenAI API client"""
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in config.py or .env file")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL
    
    
    def call_openai_api(self, extracted_data, retry_count=0):
        """
        Call OpenAI API to format extracted data into resume format
        
        Args:
            extracted_data: Dictionary of extracted resume data
            retry_count: Current retry attempt number
            
        Returns:
            str: Formatted resume in markdown format
        """
        try:
            # Convert extracted data to JSON string
            json_data = json.dumps(extracted_data, indent=2)
            
            # Create prompt
            prompt = f"""Format this JSON into a clean professional resume following the template exactly.

CRITICAL REQUIREMENTS:
1. Follow the EXACT format specified in the system prompt
2. Use bullet points (•) for all lists
3. Use **bold** for section headers and labels
4. NO tables, NO extra sections
5. Keep all numbers, percentages, and metrics
6. If projects array is empty, skip PROJECTS section
7. Format should match: Name, Experience, Education, SUMMARY, TECHNICAL SKILLS, EXPERIENCE, PROJECTS

JSON Data:
{json_data}

Return formatted markdown resume only."""
            
            # Generate response with OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": FILLING_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS
            )
            
            formatted_resume = response.choices[0].message.content
            
            # Clean up any markdown code blocks if present
            if formatted_resume.strip().startswith('```'):
                lines = formatted_resume.strip().split('\n')
                # Remove first line if it's ```markdown or ```
                if lines[0].strip() in ['```markdown', '```md', '```']:
                    lines = lines[1:]
                # Remove last line if it's ```
                if lines and lines[-1].strip() == '```':
                    lines = lines[:-1]
                formatted_resume = '\n'.join(lines)
            
            return formatted_resume.strip()
        
        except Exception as e:
            print(f"OpenAI API error: {str(e)}")
            
            # Retry 
            if retry_count < MAX_RETRIES:
                wait = RETRY_DELAY * (retry_count + 1)
                print(f"Retrying... Attempt {retry_count + 1}/{MAX_RETRIES}")
                time.sleep(wait)
                return self.call_openai_api(extracted_data, retry_count + 1)
            else:
                raise Exception(f"OpenAI API failed after {MAX_RETRIES} attempts: {str(e)}")
    
    
    def validate_resume_format(self, resume_text):
        """
        Validate that the resume has the expected format
        
        Args:
            resume_text: Formatted resume text
            
        Returns:
            bool: True if valid, raises Exception if invalid
        """
        required_sections = [
            "SUMMARY:",
            "TECHNICAL SKILLS:",
            "EXPERIENCE:"
        ]
        
        for section in required_sections:
            if section not in resume_text:
                raise ValueError(f"Missing required section: {section}")
        
        # Check for bullet points
        if "•" not in resume_text:
            raise ValueError("Resume does not contain proper bullet points")
        
        return True
    
    
    def fill_template(self, extracted_data):
        """
        Main function to fill template with extracted data
        
        Args:
            extracted_data: Dictionary of extracted resume data
            
        Returns:
            str: Formatted resume in markdown format
        """
        try:
            print("Formatting data into resume template...")
            
            # Call OpenAI API to format the data
            formatted_resume = self.call_openai_api(extracted_data)
            
            # Validate the basic format
            print("Validating resume format...")
            self.validate_resume_format(formatted_resume)
            
            print("✅ Template filling completed successfully!")
            return formatted_resume
        
        except Exception as e:
            raise Exception(f"Template filling failed: {str(e)}")


# ============================================
# CONVENIENCE FUNCTIONS
# ============================================

def fill_resume_template(extracted_data):
    """
    Convenience function to fill template with extracted data
    
    Args:
        extracted_data: Dictionary of extracted resume data
        
    Returns:
        str: Formatted resume in markdown format
    """
    filler = TemplateFiller()
    return filler.fill_template(extracted_data)


# Alias for backwards compatibility with app.py
def fill_dossier_template(extracted_data):
    """
    Alias for fill_resume_template (for backwards compatibility)
    """
    return fill_resume_template(extracted_data)


# ============================================
# TESTING FUNCTION
# ============================================

def test_template_filling(test_json_file):
    """Test the template filling with sample extracted data"""
    print("=" * 60)
    print("TESTING TEMPLATE FILLING (OpenAI)")
    print("=" * 60)
    
    try:
        # Load test data
        with open(test_json_file, 'r') as f:
            test_data = json.load(f)
        
        # Fill template
        filler = TemplateFiller()
        result = filler.fill_template(test_data)
        
        print("\n" + "=" * 60)
        print("TEMPLATE FILLING SUCCESSFUL!")
        print("=" * 60)
        print("\nFormatted Resume:")
        print(result)
        
        # Save to file
        output_file = "test_resume_output.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"\n✅ Resume saved to: {output_file}")
        
        return result
    
    except Exception as e:
        print("\n" + "=" * 60)
        print("TEMPLATE FILLING FAILED!")
        print("=" * 60)
        print(f"Error: {str(e)}")
        return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_json_file = sys.argv[1]
        test_template_filling(test_json_file)
    else:
        print("Usage: python templatefiller_updated.py <path_to_extracted_data.json>")