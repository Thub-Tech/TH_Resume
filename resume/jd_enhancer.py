"""
JD Enhancement Module - Instruction-Based
User provides JD + instructions, AI generates content
Based on exact JSON structure from prompts.py
AI REWRITES from JD - does NOT copy paste
"""

import json
import copy
import re
from openai import OpenAI
from config import (
    OPENAI_API_KEY,
    JD_MODEL,
    JD_TEMPERATURE,
    JD_MAX_TOKENS,
    MAX_RETRIES,
    RETRY_DELAY
)
import time


class JDEnhancer:
    """Enhance resume data based on JD and user instructions"""
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set")
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = JD_MODEL
    
    
    def parse_jd_and_instructions(self, text):
        """
        Parse the combined JD + instructions text
        Detects ALL sections based on keywords
        """
        instructions_match = re.search(r'INSTRUCTIONS?:\s*\n(.*)', text, re.IGNORECASE | re.DOTALL)
        
        if instructions_match:
            instructions_start = instructions_match.start()
            jd_text = text[:instructions_start].strip()
            instructions_text = text[instructions_start:].strip()
        else:
            jd_text = text
            instructions_text = text
        
        instructions_lower = instructions_text.lower()
        sections_to_enhance = []

        # ✅ SUMMARY detection
        if 'summary' in instructions_lower:
            sections_to_enhance.append('summary')

        # ✅ TECHNICAL SKILLS detection
        if any(word in instructions_lower for word in [
            'technical skills', 'skills', 'technical skill'
        ]):
            sections_to_enhance.append('technical_skills')

        # ✅ CURRENT ROLE / JOB 1 / EXPERIENCE detection
        if any(word in instructions_lower for word in [
            'responsibilities', 'current role', 'job 1', 'job1',
            'experience', 'current experience', 'current job',
            'work experience', 'role', 'first job', 'latest job',
            'recent experience', 'recent job'
        ]):
            sections_to_enhance.append('current_role_responsibilities')

        # ✅ JOB 2 detection
        if any(word in instructions_lower for word in [
            'job 2', 'job2', 'second job', 'previous job',
            'previous role', 'past job', 'past role', 'past experience'
        ]):
            sections_to_enhance.append('job2_responsibilities')

        # ✅ PROJECTS detection
        if any(word in instructions_lower for word in [
            'project', 'projects', 'key project', 'notable project'
        ]):
            sections_to_enhance.append('projects')

        # ✅ ACHIEVEMENTS detection
        if any(word in instructions_lower for word in [
            'achievement', 'achievements', 'certification',
            'certifications', 'award', 'awards'
        ]):
            sections_to_enhance.append('achievements')

        print(f"📋 Detected sections: {sections_to_enhance}")
        return jd_text, instructions_text, sections_to_enhance
    
    
    def enhance_with_jd(self, original_data, jd_and_instructions_text, retry_count=0):
        """
        Enhance resume data with JD based on user instructions
        """
        try:
            print(f"\n🔄 Starting Instruction-Based JD Enhancement...")
            
            jd_text, instructions, sections = self.parse_jd_and_instructions(jd_and_instructions_text)
            
            if not sections:
                print("⚠️  No clear instructions found, enhancing summary + skills by default")
                sections = ['summary', 'technical_skills']
            
            print(f"📋 Sections to enhance: {', '.join(sections)}")
            
            enhanced_data = copy.deepcopy(original_data)
            
            prompt = self._build_enhancement_prompt(
                original_data,
                jd_text,
                instructions,
                sections
            )
            
            print(f"🤖 Calling OpenAI API for enhancement...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a professional resume enhancement AI.

YOUR CORE RULE - NEVER COPY FROM JD:
- DO NOT copy or paste any sentence directly from the Job Description
- READ the JD → UNDERSTAND the requirement → REWRITE as a resume achievement
- Transform JD requirements into candidate accomplishment statements
- Always use PAST TENSE action verbs: Led, Managed, Developed, Implemented, Streamlined, Optimized, Delivered, Coordinated, Monitored, Ensured

TRANSFORMATION EXAMPLES:
❌ BAD (copying JD): "Maintain a live collaborative master Issue Tracker in Google Sheets"
✅ GOOD (AI rewrite): "Streamlined production incident management by maintaining real-time collaborative dashboards, ensuring 100% visibility on issue resolution status"

❌ BAD (copying JD): "Track the complete lifecycle of tickets"  
✅ GOOD (AI rewrite): "Managed end-to-end ticket lifecycle from logging to resolution, achieving consistent SLA adherence across critical production issues"

❌ BAD (copying JD): "Strong proficiency in Jira and Google Sheets"
✅ GOOD (AI rewrite): "Leveraged Jira and Google Sheets to drive data-driven incident tracking and ageing report generation"

⚠️ NEVER add any prefix like "Generated:" or "NEW:" to any point.
All points must look clean and identical in format to original points.
Make every point sound like something the CANDIDATE DID, not something the JD REQUIRES.
Always return valid JSON only."""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=JD_TEMPERATURE,
                max_tokens=JD_MAX_TOKENS,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            enhanced_data = self._apply_enhancements(
                enhanced_data,
                result,
                sections
            )
            
            print(f"✅ JD Enhancement completed successfully!")
            return enhanced_data
            
        except Exception as e:
            print(f"❌ JD Enhancement error: {str(e)}")
            
            if retry_count < MAX_RETRIES:
                wait = RETRY_DELAY * (retry_count + 1)
                print(f"🔄 Retry {retry_count + 1}/{MAX_RETRIES} in {wait}s...")
                time.sleep(wait)
                return self.enhance_with_jd(original_data, jd_and_instructions_text, retry_count + 1)
            
            print(f"⚠️  Enhancement failed, returning original data")
            return original_data
    
    
    def _build_enhancement_prompt(self, original_data, jd_text, instructions, sections):
        """Build prompt using exact JSON structure from prompts.py"""
        
        experience = original_data.get('experience', [])
        current_role = experience[0] if len(experience) > 0 else {}
        job2_role = experience[1] if len(experience) > 1 else {}
        
        prompt = f"""You are enhancing a resume based on a Job Description and user instructions.

CRITICAL RULES:
1. KEEP ALL ORIGINAL CONTENT - Never remove or replace existing text
2. GENERATE 2-3 NEW POINTS for each requested section based on the JD
3. ⚠️ NEVER COPY JD TEXT - Always rewrite as candidate achievement statements
4. Use PAST TENSE action verbs - Led, Managed, Developed, Streamlined, Optimized
5. Make every point sound like something the CANDIDATE DID
6. Add metrics/numbers where possible (e.g., "reduced by 30%", "improved by 20%")
7. ⚠️ NEVER add any prefix like "Generated:" or "NEW:" to any point

JOB DESCRIPTION:
{jd_text}

USER INSTRUCTIONS:
{instructions}

ORIGINAL RESUME JSON STRUCTURE:
{{
  "name": "{original_data.get('name', 'N/A')}",
  "total_experience": "{original_data.get('total_experience', 'N/A')}",
  "education": "{original_data.get('education', 'N/A')}",
  
  "summary ({len(original_data.get('summary', []))} existing points)":
  {json.dumps(original_data.get('summary', []), indent=2)},
  
  "technical_skills (existing)":
  {json.dumps(original_data.get('technical_skills', {}), indent=2)},
  
  "experience[0] - Current Role":
  {{
    "company": "{current_role.get('company', 'N/A')}",
    "designation": "{current_role.get('designation', 'N/A')}",
    "duration": "{current_role.get('duration', 'N/A')}",
    "responsibilities ({len(current_role.get('responsibilities', []))} existing points)":
    {json.dumps(current_role.get('responsibilities', []), indent=2)}
  }},
  
  "experience[1] - Job 2":
  {{
    "company": "{job2_role.get('company', 'N/A')}",
    "designation": "{job2_role.get('designation', 'N/A')}",
    "duration": "{job2_role.get('duration', 'N/A')}",
    "responsibilities ({len(job2_role.get('responsibilities', []))} existing points)":
    {json.dumps(job2_role.get('responsibilities', []), indent=2)}
  }},
  
  "projects (existing)":
  {json.dumps(original_data.get('projects', []), indent=2)},
  
  "achievements (existing)":
  {json.dumps(original_data.get('achievements', []), indent=2)}
}}

SECTIONS TO ENHANCE: {', '.join(sections)}

YOUR TASK - For each section in SECTIONS TO ENHANCE:
"""
        
        if 'summary' in sections:
            prompt += f"""
━━━ SUMMARY ENHANCEMENT ━━━
- Keep all {len(original_data.get('summary', []))} existing summary points AS IS
- GENERATE 2-3 NEW points from the JD
- Rewrite JD requirements as candidate strengths/expertise statements
- Use present tense for summary (e.g., "Experienced in...", "Proven expertise in...")
- Return: "enhanced_summary" → array with ALL points (original + new)
"""

        if 'technical_skills' in sections:
            prompt += """
━━━ TECHNICAL SKILLS ENHANCEMENT ━━━
- Keep ALL existing skill categories and skills AS IS
- GENERATE 3-5 new relevant skills/tools mentioned in the JD
- Add to existing categories OR create new category if needed
- Only add skills relevant to this candidate's profile
- Return: "enhanced_technical_skills" → dict with ALL skills (original + new)
"""

        if 'current_role_responsibilities' in sections:
            prompt += f"""
━━━ CURRENT ROLE (experience[0]) RESPONSIBILITIES ENHANCEMENT ━━━
- Keep all {len(current_role.get('responsibilities', []))} existing responsibility points AS IS
- GENERATE 2-3 NEW points - rewrite JD requirements as things candidate DID
- Use PAST TENSE: Led, Managed, Developed, Streamlined, Optimized, Delivered
- Add metrics where possible (e.g., "reduced X by Y%", "improved Z by N%")
- Sound like actual work done at {current_role.get('company', 'current company')}
- Return: "enhanced_current_responsibilities" → array with ALL points (original + new)
"""

        if 'job2_responsibilities' in sections:
            prompt += f"""
━━━ JOB 2 (experience[1]) RESPONSIBILITIES ENHANCEMENT ━━━
- Keep all {len(job2_role.get('responsibilities', []))} existing responsibility points AS IS
- GENERATE 2-3 NEW points - rewrite JD requirements as things candidate DID
- Use PAST TENSE: Led, Managed, Developed, Streamlined, Optimized, Delivered
- Add metrics where possible
- Sound like actual work done at {job2_role.get('company', 'previous company')}
- Return: "enhanced_job2_responsibilities" → array with ALL points (original + new)
"""

        if 'projects' in sections:
            prompt += f"""
━━━ PROJECTS ENHANCEMENT ━━━
- Keep all {len(original_data.get('projects', []))} existing projects AS IS
- GENERATE 1-2 NEW project descriptions inspired by JD requirements
- Rewrite as actual projects the candidate built/delivered
- Return: "enhanced_projects" → array with ALL projects (original + new)
"""

        if 'achievements' in sections:
            prompt += f"""
━━━ ACHIEVEMENTS ENHANCEMENT ━━━
- Keep all {len(original_data.get('achievements', []))} existing achievements AS IS
- GENERATE 1-2 NEW achievements inspired by JD requirements
- Make them sound realistic, specific, and measurable
- Return: "enhanced_achievements" → array with ALL achievements (original + new)
"""

        prompt += """

RETURN FORMAT (JSON only - include only enhanced sections):
{
  "enhanced_summary": ["original point 1", "original point 2", ..., "new point 1"],
  "enhanced_technical_skills": {"existing category": ["skill1", "NEW_SKILL"], "New Category": ["skill"]},
  "enhanced_current_responsibilities": ["original resp 1", ..., "new resp 1"],
  "enhanced_job2_responsibilities": ["original resp 1", ..., "new resp 1"],
  "enhanced_projects": ["original project 1", ..., "new project"],
  "enhanced_achievements": ["original achievement 1", ..., "new achievement"]
}

⚠️ FINAL REMINDER:
- DO NOT copy any sentence from the JD directly
- REWRITE every new point as a candidate achievement
- ALL original points must be included unchanged
- Only return keys for sections that were requested
- ⚠️ DO NOT add any prefix like "Generated:" or "NEW:" to any point
- All points must look clean - no labels, no prefixes, no markers
- Return ONLY valid JSON
"""
        
        return prompt


    # ============================================
    # CLEAN PREFIX METHOD
    # ============================================
    def _clean_prefix(self, points_list):
        """
        Remove Generated:/NEW: prefix from AI-generated points
        Safety net in case AI still adds prefix despite instructions
        """
        cleaned = []
        for point in points_list:
            # Remove "Generated: " prefix
            point = re.sub(r'^Generated:\s*', '', point, flags=re.IGNORECASE)
            # Remove "NEW: " prefix
            point = re.sub(r'^NEW:\s*', '', point, flags=re.IGNORECASE)
            # Remove "New: " prefix
            point = re.sub(r'^New:\s*', '', point, flags=re.IGNORECASE)
            # Remove "Added: " prefix
            point = re.sub(r'^Added:\s*', '', point, flags=re.IGNORECASE)
            cleaned.append(point.strip())
        return cleaned


    # ============================================
    # APPLY ENHANCEMENTS
    # ============================================
    def _apply_enhancements(self, data, enhancements, sections):
        """Apply enhancements to the exact JSON structure from prompts.py"""
        
        try:
            # ✅ Summary
            if 'summary' in sections and 'enhanced_summary' in enhancements:
                new_summary = enhancements['enhanced_summary']
                if isinstance(new_summary, list) and len(new_summary) > 0:
                    new_summary = self._clean_prefix(new_summary)
                    data['summary'] = new_summary
                    print(f"✅ Summary: {len(data['summary'])} points total")

            # ✅ Technical Skills
            if 'technical_skills' in sections and 'enhanced_technical_skills' in enhancements:
                new_skills = enhancements['enhanced_technical_skills']
                if isinstance(new_skills, dict):
                    data['technical_skills'] = new_skills
                    print(f"✅ Technical Skills: {len(new_skills)} categories")

            # ✅ Current Role (experience[0]) Responsibilities
            if 'current_role_responsibilities' in sections and 'enhanced_current_responsibilities' in enhancements:
                new_resp = enhancements['enhanced_current_responsibilities']
                if isinstance(new_resp, list) and len(new_resp) > 0:
                    new_resp = self._clean_prefix(new_resp)
                    if data.get('experience') and len(data['experience']) > 0:
                        data['experience'][0]['responsibilities'] = new_resp
                        print(f"✅ Current Role: {len(new_resp)} points total")

            # ✅ Job 2 (experience[1]) Responsibilities
            if 'job2_responsibilities' in sections and 'enhanced_job2_responsibilities' in enhancements:
                new_resp2 = enhancements['enhanced_job2_responsibilities']
                if isinstance(new_resp2, list) and len(new_resp2) > 0:
                    new_resp2 = self._clean_prefix(new_resp2)
                    if data.get('experience') and len(data['experience']) > 1:
                        data['experience'][1]['responsibilities'] = new_resp2
                        print(f"✅ Job 2: {len(new_resp2)} points total")

            # ✅ Projects
            if 'projects' in sections and 'enhanced_projects' in enhancements:
                new_projects = enhancements['enhanced_projects']
                if isinstance(new_projects, list) and len(new_projects) > 0:
                    new_projects = self._clean_prefix(new_projects)
                    data['projects'] = new_projects
                    print(f"✅ Projects: {len(new_projects)} items total")

            # ✅ Achievements
            if 'achievements' in sections and 'enhanced_achievements' in enhancements:
                new_achievements = enhancements['enhanced_achievements']
                if isinstance(new_achievements, list) and len(new_achievements) > 0:
                    new_achievements = self._clean_prefix(new_achievements)
                    data['achievements'] = new_achievements
                    print(f"✅ Achievements: {len(new_achievements)} items total")

            return data
            
        except Exception as e:
            print(f"⚠️  Error applying enhancements: {e}")
            return data
    
    
    def validate_input(self, text):
        """Validate input text"""
        if not text or len(text.strip()) == 0:
            return False, "Input is empty"
        
        if len(text.strip()) < 100:
            return False, "Input too short (minimum 100 characters)"
        
        if len(text) > 15000:
            return False, "Input too long (maximum 15,000 characters)"
        
        return True, ""


# ============================================
# CONVENIENCE FUNCTION
# ============================================

def enhance_resume_with_jd(original_data, jd_and_instructions_text):
    """
    Main function called from app.py
    
    Args:
        original_data (dict): Original resume JSON data
        jd_and_instructions_text (str): JD + user instructions
        
    Returns:
        dict: Enhanced resume data
    """
    enhancer = JDEnhancer()
    
    is_valid, error_msg = enhancer.validate_input(jd_and_instructions_text)
    if not is_valid:
        print(f"⚠️  Validation failed: {error_msg}")
        return original_data
    
    return enhancer.enhance_with_jd(original_data, jd_and_instructions_text)


if __name__ == "__main__":
    print("✅ JD Enhancer (Instruction-Based) loaded successfully")