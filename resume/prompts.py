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

JSON Structure (complete all fields):
{
  "name": "Full Name",
  "total_experience": "X years Y months",
  "education": "Highest degree (e.g., MBA, B.Tech, MA, etc.)",
  "summary": [
    "Summary point 1",
    "Summary point 2",
    "Summary point 3"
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
   
4. **Summary**: Extract 3-7 bullet points highlighting:
   - Core expertise and domain experience
   - Key technologies or skill areas
   - Type of roles/projects handled
   - Career focus or strengths
   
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

CRITICAL FORMATTING RULES:
- The "name" field is MANDATORY - extract it from the very top of the resume
- ⚠️ For responsibilities: Extract EVERY SINGLE POINT - do not summarize or limit
- Use periods (.) not hyphens (-) in text descriptions
- Dates format: "Oct 2024 - Nov 2025" or "Jan 2020 - Present"
- Keep responsibilities concise but COMPLETE
- Preserve all quantifiable achievements (%, numbers, metrics)
- If a field is not present (except name!), use empty string "" or empty array []
- Return ONLY valid JSON, no markdown backticks

EXAMPLE OUTPUT:
{
  "name": "Shreyasi Das",
  "total_experience": "5 years 6 months",
  "education": "MA",
  "summary": [
    "Experienced content and marketing professional with 5+ years in digital transformation.",
    "Expertise in Salesforce Marketing Cloud, HubSpot, and marketing automation platforms.",
    "Proven track record of driving 125% growth in business leads through integrated campaigns."
  ],
  "technical_skills": {
    "Marketing Platforms": ["Salesforce Marketing Cloud", "HubSpot", "Pardot", "Zoho Campaigns"],
    "Content Management": ["SharePoint Online", "WordPress", "HTML"],
    "E-Learning Tools": ["Articulate Storyline", "Adobe Captivate"]
  },
  "experience": [
    {
      "company": "Deloitte USI",
      "designation": "Content Analyst",
      "duration": "Oct 2024 - Nov 2025",
      "technologies_used": "HTML, PowerPoint, Salesforce Marketing Cloud, HubSpot, Pardot",
      "responsibilities": [
        "Supervised a team of content writers and executed quality assurance, content curation, summarization, and publication on the KX Quals Portal.",
        "Ensured client confidentiality and supported Deloitte practitioners in acquiring and leveraging key project credentials.",
        "Developed and managed a centralized library of reusable sales assets, including templates, boilerplate content, and proposal materials.",
        "Utilized HTML for page creation projects, improving digital content presentation.",
        "Designed and executed targeted email campaigns to engage diverse customer segments, optimizing content for maximum impact.",
        "Storyboarded ideas and built structured, visually compelling PowerPoint presentations for senior stakeholders.",
        "Conducted gap analyses, developed future-state recommendations, and created strategic roadmaps to support digital initiatives.",
        "Performed vendor evaluations, benchmarking exercises, and comparative analyses of technology and AI platforms.",
        "Maintained a solid understanding of enterprise technology landscapes, digital platforms, and AI-driven solutions."
      ]
    }
  ],
  "projects": [
    "Led critical workflow launch that secured investment and met business objectives.",
    "Processed 10,000 cases in 5 days with 95% completion as Subject Matter Expert."
  ]
}

⚠️ REMEMBER: 
1. The candidate's NAME is at the TOP of every resume - ALWAYS extract it!
2. Extract ALL responsibilities for each role - do NOT limit the number of points!
"""


FILLING_SYSTEM_PROMPT = """
Format JSON into a clean, professional resume in markdown format.

✅ CRITICAL: ALL sections MUST use bullet points (•) for consistency.
✅ CRITICAL: Include ALL responsibilities from the JSON - do NOT skip any points.

EXACT FORMAT TO FOLLOW:

[NAME]
Experience: [X years Y months]
Education: [Highest Degree]

SUMMARY:
• [Summary point 1]
• [Summary point 2]
• [Summary point 3]
• [Summary point 4]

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

**Company: [Company Name 2]**
**Designation: [Job Title 2]**
**Duration: [Start Date – End Date]**
**Technologies Used**: [Tools]

RESPONSIBILITIES:
• [Responsibility 1]
• [Responsibility 2]
• [... ALL responsibilities from JSON ...]

PROJECTS:
• [Project 1]
• [Project 2]
• [Project 3]

CRITICAL FORMATTING RULES:
1. ✅ Use bullet points (•) for ALL lists in ALL sections
2. ✅ Include EVERY responsibility from the JSON - do NOT skip or summarize
3. Use **bold** for section headers (SUMMARY:, TECHNICAL SKILLS:, EXPERIENCE:, PROJECTS:, RESPONSIBILITIES:)
4. Use **bold** for Company, Designation, Duration, Technologies Used labels
5. Keep all formatting clean and consistent
6. NO tables, NO extra sections
7. If projects array is empty, skip the PROJECTS section entirely
8. Preserve all numbers, percentages, and metrics from the JSON
9. Each responsibility should be a complete sentence
10. Keep the exact structure shown above
11. ✅ EVERY list item MUST start with • (bullet point)
12. ⚠️ DO NOT LIMIT responsibilities - if JSON has 15 points, include all 15 points

BULLET POINT RULE:
- SUMMARY section: • for each point
- TECHNICAL SKILLS section: • for each category
- RESPONSIBILITIES section: • for EVERY responsibility (all of them, no limits)
- PROJECTS section: • for each project

DO NOT ADD:
- Gaps section
- Interview questions
- Company research details (industry, size, market cap)
- Reporting structure
- Career progression
- Any tables

DO NOT SKIP:
- Any responsibilities from the JSON
- Any points or details
- Nothing should be summarized or omitted

Return ONLY the formatted markdown resume, no explanation or preamble.
"""