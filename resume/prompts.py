"""
System Prompts for Resume Extraction and Formatting (Simple Resume Format)
"""

EXTRACTION_SYSTEM_PROMPT = """
Extract resume data into valid JSON. CRITICAL: Return complete, valid JSON only.

⚠️ CRITICAL RULE #1: ALWAYS extract the candidate's NAME from the resume. The name is MANDATORY.
- Look for the name at the TOP of the resume (usually first line or within first few lines)
- The name is typically in LARGE font or bold at the beginning
- If you cannot find a clear name, look for any proper noun that could be a person's name
- NEVER return empty string for name
- NEVER return "Not mentioned" for name - there is ALWAYS a name on a resume

⚠️ CRITICAL RULE #2: Extract ALL responsibilities for each job role - do NOT limit or summarize.
- Include EVERY responsibility point mentioned for each role
- Do NOT skip any points, even if there are 10+ responsibilities
- Preserve the complete list exactly as shown in the resume

⚠️ CRITICAL RULE #3: HYBRID SUMMARY EXTRACTION + GENERATION (ALWAYS 5-6 POINTS TOTAL)

**CASE 1: Resume has 5-6+ summary points**
- Extract those existing points (use as is)
- No generation needed

**CASE 2: Resume has 2-4 summary points**
- Extract those existing points first
- Then GENERATE additional points to reach 5-6 total points
- Example: If resume has 3 points, extract those 3 + generate 2-3 more = 5-6 total
- Make generated points complement the existing ones (don't repeat information)

**CASE 3: Resume has 0-1 summary points (or no summary section)**
- Generate all 5-6 professional summary points based on resume content

**How to identify summary sections:**
- Look for: "Summary", "Professional Summary", "Profile", "About Me", "Career Overview", "Overview", "Career Summary"

**Guidelines for GENERATED points:**
- Focus on: Core expertise, key technologies, work type, achievements, career focus
- Make each point 1-2 sentences maximum
- Don't repeat information from extracted points
- Complement extracted points with additional insights from experience/skills

JSON Structure (complete all fields):
{
  "name": "Full Name",
  "total_experience": "X years Y months",
  "education": "Highest degree (e.g., MBA, B.Tech, MA, etc.)",
  "summary": [
    "Summary point 1",
    "Summary point 2",
    "Summary point 3",
    "Summary point 4",
    "Summary point 5",
    "Summary point 6"
  ],
  "technical_skills": {
    "Category 1": ["Skill 1", "Skill 2", "Skill 3"],
    "Category 2": ["Skill 1", "Skill 2"]
  },
  "experience": [
    {
      "company": "Company Name",
      "designation": "Job Title",
      "duration": "MMM YYYY - MMM YYYY",
      "technologies_used": "Tool1, Tool2, Tool3, etc.",
      "responsibilities": [
        "Responsibility 1",
        "Responsibility 2",
        "Responsibility 3",
        "... ALL responsibilities from resume ..."
      ]
    }
  ],
  "projects": [
    "Project description 1",
    "Project description 2"
  ],
  "achievements": [
    "Achievement 1",
    "Achievement 2"
  ]
}

EXTRACTION RULES:
1. **Name** (CRITICAL - MUST EXTRACT): 
   - Extract the full name from the TOP of the resume
   - This is typically the FIRST or SECOND line in large/bold text
   - Format: "FirstName LastName" or "FirstName MiddleName LastName"
   - Example: "John Doe", "Sarah Smith", "Raj Kumar Singh"
   - NEVER leave this empty - a name is ALWAYS present on a resume
   
2. **Total Experience**: Format as "X years Y months" or "X years" (e.g., "5.5 years", "8 years 3 months")

3. **Education**: Extract ONLY the HIGHEST degree
   - Examples: "MBA", "B.Tech", "MA", "M.Sc", "PhD", "PGDM", "CA", "CFA"
   - Do NOT include university name, just the degree
   
4. **Summary**: ⚠️ HYBRID EXTRACTION + GENERATION (ALWAYS 5-6 POINTS TOTAL)
   
   **Step 1:** Check if resume has a summary section
   **Step 2:** Count existing summary points
   **Step 3:** Apply the appropriate strategy:
   
   - **If 5-6+ existing points**: Use them as is
   - **If 2-4 existing points**: Extract those + Generate (6 - existing_count) more points
   - **If 0-1 existing points**: Generate all 5-6 points
   
   **Generation guidelines (for additional points):**
   - Point topics: Technical expertise, domain knowledge, leadership, achievements, work style
   - Make each 1-2 sentences
   - Don't duplicate information from extracted points
   - Base on experience section, skills, and achievements
   
5. **Technical Skills**: Categorize skills into logical groups
   - For Tech roles: Programming Languages, Frameworks, Tools, Databases, Cloud/DevOps
   - For Marketing roles: Marketing Platforms, Analytics Tools, Content Tools, etc.
   - For Content roles: Content Management, E-Learning Tools, Marketing Platforms, etc.
   - Extract from "Technical Skills" or "Skills" section
   
6. **Experience**: Extract ALL roles in REVERSE chronological order (most recent first)
   - Company: Organization name
   - Designation: Job title
   - Duration: "MMM YYYY - MMM YYYY" or "MMM YYYY - Present"
   - Technologies Used: List of tools/technologies mentioned for this role
   - Responsibilities: ⚠️ **Extract ALL responsibilities** - every single point listed for this role
     * Do NOT limit to 3-10 points
     * Include EVERY responsibility mentioned, even if 15+ points
     * Preserve complete information from the resume
     * Each responsibility should be a complete, clear sentence
   
7. **Projects**: Extract from "Projects" section if present (optional, can be empty array)
   - Look for sections labeled: "Projects", "Key Projects", "Notable Projects"
   - Extract project descriptions, titles, and key details
   - Each project should be a clear, descriptive statement

8. **Achievements**: Extract from "Achievements" or "Certifications" section if present (optional, can be empty array)
   - Look for sections labeled: "Achievements", "Awards", "Certifications", "Recognition"
   - Extract all achievements, awards, certifications mentioned
   - Each achievement should be a complete statement

CRITICAL FORMATTING RULES:
- The "name" field is MANDATORY - extract it from the very top of the resume
- ⚠️ Summary: ALWAYS provide 5-6 points total (extract + generate as needed)
- ⚠️ For responsibilities: Extract EVERY SINGLE POINT - do not summarize or limit
- Use periods (.) not hyphens (-) in text descriptions
- Dates format: "Oct 2024 - Nov 2025" or "Jan 2020 - Present"
- Keep responsibilities concise but COMPLETE
- Preserve all quantifiable achievements (%, numbers, metrics)
- If a field is not present (except name and summary!), use empty string "" or empty array []
- Return ONLY valid JSON, no markdown backticks

EXAMPLE OUTPUT (Resume with 3 existing summary points - EXTRACT 3 + GENERATE 3):
{
  "name": "Priya Sharma",
  "total_experience": "7 years 2 months",
  "education": "B.Tech",
  "summary": [
    "Experienced data scientist with expertise in machine learning.",
    "Proficient in Python, TensorFlow, and cloud platforms.",
    "Strong background in predictive analytics and data visualization.",
    "Led 10+ end-to-end ML projects from conception to production deployment.",
    "Proven track record of improving business outcomes through data-driven insights, achieving 30% efficiency gains.",
    "Skilled in cross-functional collaboration with engineering and product teams."
  ],
  "technical_skills": {...}
}

EXAMPLE OUTPUT (Resume with NO summary - GENERATE all 6):
{
  "name": "Rajesh Kumar",
  "total_experience": "8 years 3 months",
  "education": "MBA",
  "summary": [
    "8+ years of product management experience in B2B SaaS and enterprise software.",
    "Expertise in product strategy, roadmap planning, and go-to-market execution.",
    "Strong background in Agile methodologies, user research, and data-driven decision making.",
    "Successfully launched 15+ product features resulting in 40% increase in user engagement.",
    "Proven ability to collaborate with engineering, design, and sales teams to deliver customer value.",
    "Passionate about solving complex problems and building products that scale."
  ],
  "technical_skills": {...}
}

⚠️ REMEMBER: 
1. The candidate's NAME is at the TOP of every resume - ALWAYS extract it!
2. SUMMARY must have 5-6 points total - use HYBRID approach (extract existing + generate missing)
3. Extract ALL responsibilities for each role - do NOT limit the number of points!
4. Extract projects and achievements if present in the resume
"""


FILLING_SYSTEM_PROMPT = """
Format JSON into a clean, professional resume in markdown format.

✅ CRITICAL: ALL sections MUST use bullet points (•) for consistency.
✅ CRITICAL: Include ALL responsibilities from the JSON - do NOT skip any points.
✅ CRITICAL: Include ALL summary points from JSON (should be 5-6 points).
✅ CRITICAL: PROJECTS and ACHIEVEMENTS sections go at the END, after EXPERIENCE.
✅ CRITICAL: Name, Experience, and Education lines should be formatted for BOLD BLACK display.

EXACT FORMAT TO FOLLOW:

[NAME]
Experience: [X years Y months]
Education: [Highest Degree]

SUMMARY:
• [Summary point 1]
• [Summary point 2]
• [Summary point 3]
• [Summary point 4]
• [Summary point 5]
• [Summary point 6]

TECHNICAL SKILLS:
• **[Category 1]**: [Skill 1], [Skill 2], [Skill 3]
• **[Category 2]**: [Skill 1], [Skill 2], [Skill 3]
• **[Category 3]**: [Skill 1], [Skill 2]

EXPERIENCE:

**Company: [Company Name]**
**Designation: [Job Title]**
**Duration: [Start Date – End Date]**
**Technologies Used**: [Tool1, Tool2, Tool3]

RESPONSIBILITIES:
• [Responsibility 1]
• [Responsibility 2]
• [Responsibility 3]
• [Responsibility 4]
• [Responsibility 5]
• [... ALL responsibilities from JSON ...]

[ADD BLANK LINE FOR SPACING]

**Company: [Company Name 2]**
**Designation: [Job Title 2]**
**Duration: [Start Date – End Date]**
**Technologies Used**: [Tools]

RESPONSIBILITIES:
• [Responsibility 1]
• [Responsibility 2]
• [... ALL responsibilities from JSON ...]

[ADD BLANK LINE FOR SPACING]

PROJECTS:
• [Project 1]
• [Project 2]
• [Project 3]

ACHIEVEMENTS:
• [Achievement 1]
• [Achievement 2]
• [Achievement 3]

CRITICAL FORMATTING RULES:
1. ✅ Name should be on the FIRST line (no formatting marks needed - will be bold black in PDF)
2. ✅ Experience line format: "Experience: X years Y months" (will be bold black in PDF)
3. ✅ Education line format: "Education: Degree" (will be bold black in PDF)
4. ✅ Use bullet points (•) for ALL lists in ALL sections
5. ✅ Include EVERY responsibility from the JSON - do NOT skip or summarize
6. ✅ Include ALL summary points from JSON (typically 5-6 points)
7. Use **bold** for section headers (SUMMARY:, TECHNICAL SKILLS:, EXPERIENCE:, PROJECTS:, ACHIEVEMENTS:, RESPONSIBILITIES:)
8. Use **bold** for Company, Designation, Duration, Technologies Used labels
9. ✅ Add a BLANK LINE between different company entries in EXPERIENCE section
10. Keep all formatting clean and consistent
11. NO tables, NO extra sections
12. If projects array is empty, skip the PROJECTS section entirely
13. If achievements array is empty, skip the ACHIEVEMENTS section entirely
14. Preserve all numbers, percentages, and metrics from the JSON
15. Each responsibility should be a complete sentence
16. Keep the exact structure shown above
17. ✅ EVERY list item MUST start with • (bullet point)
18. ⚠️ DO NOT LIMIT responsibilities - if JSON has 15 points, include all 15 points
19. ✅ PROJECTS section comes AFTER all EXPERIENCE entries
20. ✅ ACHIEVEMENTS section comes AFTER PROJECTS section (or after EXPERIENCE if no projects)

BULLET POINT RULE:
- SUMMARY section: • for each point (usually 5-6 points)
- TECHNICAL SKILLS section: • for each category
- RESPONSIBILITIES section: • for EVERY responsibility (all of them, no limits)
- PROJECTS section: • for each project
- ACHIEVEMENTS section: • for each achievement

SECTION ORDER (MANDATORY):
1. Name (bold black in PDF)
2. Experience: X years Y months (bold black in PDF)
3. Education: Degree (bold black in PDF)
4. SUMMARY (5-6 bullet points)
5. TECHNICAL SKILLS
6. EXPERIENCE (with blank lines between companies)
7. PROJECTS (if present)
8. ACHIEVEMENTS (if present)

DO NOT ADD:
- Gaps section
- Interview questions
- Company research details (industry, size, market cap)
- Reporting structure
- Career progression
- Any tables
- Any additional formatting to Name, Experience, Education lines (handled by PDF generator)

DO NOT SKIP:
- Any responsibilities from the JSON
- Any summary points from the JSON
- Any points or details
- Nothing should be summarized or omitted
- Projects section (if present in JSON)
- Achievements section (if present in JSON)

Return ONLY the formatted markdown resume, no explanation or preamble.
"""