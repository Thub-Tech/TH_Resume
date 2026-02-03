import json
import time
from typing import Dict, List
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL, MAX_RETRIES, RETRY_DELAY

DEBUG = False  # Set to True to see raw API responses


class CompanyResearcher:
    """
    Research company information using OpenAI API
    Supports both synchronous and asynchronous (parallel) research
    """

    def __init__(self):
        """Initialize the company researcher with OpenAI API client"""
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in config.py or .env file")

        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = OPENAI_MODEL

    def research_company(self, company_name: str, retry_count: int = 0) -> Dict:
        """
        Research a single company synchronously

        Args:
            company_name: Name of the company to research
            retry_count: Current retry attempt number

        Returns:
            dict with: company_industry_type, organization_size, market_cap, company_description
        """

        # Skip if company name is empty or placeholder
        if not company_name or company_name in ["Not mentioned in resume", "N/A", "Unknown"]:
            return self._get_default_company_info()

        prompt = f"""Research the company: {company_name}

Provide accurate, factual information in plain text format with these exact field names:

INDUSTRY: [Primary industry category]
SIZE: [Company size description]
MARKET_CAP: [Market capitalization or status]
DESCRIPTION: [Brief 2-line company description]

GUIDELINES:

1. INDUSTRY TYPE - Use ONE of these categories:
   - Banking
   - NBFC (Non-Banking Financial Company)
   - Financial Services
   - Technology / IT Services
   - E-commerce
   - Manufacturing
   - Consulting
   - Healthcare / Pharmaceuticals
   - Education / EdTech
   - Real Estate
   - Telecommunications
   - Media & Entertainment
   - Automotive
   - Energy / Oil & Gas
   - FMCG (Fast Moving Consumer Goods)
   - Retail
   - Insurance
   - Logistics / Supply Chain
   - Agriculture / AgriTech
   - Travel & Hospitality
   - Other (specify if none match)

2. ORGANIZATION SIZE - Choose ONE:
   - "Large, established market leader" (10,000+ employees, well-known brand, market leader)
   - "Mid-size company" (1,000-10,000 employees, established presence)
   - "Small company" (100-1,000 employees)
   - "Startup" (Less than 100 employees or founded in last 5 years)
   - Add context if available (e.g., "Large, established market leader with 50,000+ employees globally")

3. MARKET CAP - Provide accurate data:
   - For PUBLIC Indian companies: Use format "₹X,XX,XXX Cr" (e.g., "₹1,50,000 Cr")
   - For PUBLIC US/Global companies: Use format "$XX Billion" (e.g., "$500 Billion")
   - For PRIVATE companies: Use "Private company" or "Privately held"
   - If unknown: Use "Not publicly available"
   - Include "as of [year]" if data is not current

4. COMPANY DESCRIPTION - Exactly 2 lines:
   - Line 1: What the company does (core business)
   - Line 2: Market position, notable facts, or achievements
   - Maximum 150 characters total
   - Focus on business impact and industry standing

EXAMPLES:

Example 1 (Indian Public Company):
INDUSTRY: Banking
SIZE: Large, established market leader with 120,000+ employees
MARKET_CAP: ₹5,50,000 Cr (as of 2024)
DESCRIPTION: India's largest private sector bank with comprehensive banking and financial services. Serves over 60 million customers across retail, corporate, and investment banking.

Example 2 (US Tech Company):
INDUSTRY: Technology / IT Services
SIZE: Large, established market leader with 150,000+ employees globally
MARKET_CAP: $2.5 Trillion (as of 2024)
DESCRIPTION: Leading technology company specializing in consumer electronics, software, and online services. Known for innovative products and strong brand loyalty worldwide.

Example 3 (Indian Startup):
INDUSTRY: E-commerce
SIZE: Startup with rapid growth trajectory
MARKET_CAP: Private company (valued at $2 Billion in Series D)
DESCRIPTION: Fast-growing social commerce platform connecting sellers with customers. Backed by major investors with presence in 500+ cities.

Example 4 (Private Consulting):
INDUSTRY: Consulting
SIZE: Large, established market leader with 700,000+ employees
MARKET_CAP: Private company
DESCRIPTION: Global professional services firm providing strategy, consulting, and technology services. One of the Big Four accounting firms with presence in 150+ countries.

IMPORTANT:
- Be factually accurate - verify company details
- Use current data (2024-2025 preferred)
- For Indian companies, prefer ₹ Crores format
- For global companies, use $ Billions format
- If uncertain, indicate with "Approximately" or "Estimated"
- Return ONLY the four fields in plain text format (INDUSTRY, SIZE, MARKET_CAP, DESCRIPTION)
- Each field on a new line
- No extra text, no markdown, no explanations

Example output format:
INDUSTRY: Banking
SIZE: Large, established market leader with 120,000+ employees
MARKET_CAP: ₹5,50,000 Cr (as of 2024)
DESCRIPTION: India's largest private sector bank with comprehensive banking and financial services. Serves over 60 million customers across retail, corporate, and investment banking.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a business research expert who provides accurate company information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )

            # Parse plain text response
            text = response.choices[0].message.content.strip()

            # Debug: Print raw response 
            if DEBUG:
                print(f"\n--- RAW RESPONSE for {company_name} ---")
                print(text)
                print("--- END RAW RESPONSE ---\n")

            # Parse plain text format
            data = self._parse_plain_text_response(text, company_name)

            return data

        except Exception as e:
            print(f"⚠️  Error researching company {company_name}: {e}")
            if retry_count < MAX_RETRIES:
                time.sleep(RETRY_DELAY * (retry_count + 1))
                return self.research_company(company_name, retry_count + 1)
            return self._get_default_company_info()

    def _parse_plain_text_response(self, text: str, company_name: str) -> Dict:
        """
        Parse plain text response into structured dict

        Args:
            text: Plain text response from API
            company_name: Name of company being researched

        Returns:
            dict with company information
        """
        # Start with defaults
        data = self._get_default_company_info()

        # Parse line by line
        lines = text.strip().split('\n')

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # Look for field markers
            if line.upper().startswith('INDUSTRY:'):
                value = line.split(':', 1)[1].strip()
                # Clean backslashes and extra whitespace
                value = value.replace('\\', '').strip()
                if value:
                    data['company_industry_type'] = value

            elif line.upper().startswith('SIZE:'):
                value = line.split(':', 1)[1].strip()
                # Clean backslashes and extra whitespace
                value = value.replace('\\', '').strip()
                if value:
                    data['organization_size'] = value

            elif line.upper().startswith('MARKET_CAP:') or line.upper().startswith('MARKETCAP:'):
                value = line.split(':', 1)[1].strip()
                # Clean backslashes and extra whitespace
                value = value.replace('\\', '').strip()
                if value:
                    data['market_cap'] = value

            elif line.upper().startswith('DESCRIPTION:'):
                # Description is last field - collect ALL remaining text aggressively
                value = line.split(':', 1)[1].strip()

                # Collect ALL remaining lines (even if incomplete due to truncation)
                if i < len(lines) - 1:
                    remaining_lines = []
                    for remaining_line in lines[i + 1:]:
                        cleaned = remaining_line.strip()
                        # Skip truly empty lines only
                        if not cleaned:
                            continue
                        # Stop if we hit another field marker (shouldn't happen but be safe)
                        if any(cleaned.upper().startswith(m) for m in ['INDUSTRY:', 'SIZE:', 'MARKET_CAP:', 'MARKETCAP:']):
                            break
                        remaining_lines.append(cleaned)

                    if remaining_lines:
                        # Join with space
                        value = f"{value} {' '.join(remaining_lines)}"

                # Clean backslashes, extra whitespace, and normalize
                value = value.replace('\\', '').replace('\n', ' ').strip()
                # Remove multiple spaces
                value = ' '.join(value.split())

                # Accept description even if short or incomplete (as long as it's not the default error message)
                # This handles cases where description got truncated by token limit
                if value and value not in ["Company information not available", "Not available"]:
                    data['company_description'] = value
                break  

        return data

    def research_companies_parallel(self, company_names: List[str]) -> List[Dict]:
        """
        Research multiple companies in parallel (faster)

        Args:
            company_names: List of company names to research

        Returns:
            List of dicts with company information (same order as input)
        """
        print(f"\nResearching {len(company_names)} companies - parallel...")

        results = []
        for idx, company_name in enumerate(company_names):
            print(f"  [{idx+1}/{len(company_names)}] Researching: {company_name}")
            result = self.research_company(company_name)
            results.append(result)
            # Small delay to avoid rate limiting
            if idx < len(company_names) - 1:
                time.sleep(1)

        print(f"Company research completed for {len(company_names)} companies\n")
        return results

    def _get_default_company_info(self) -> Dict:
        """
        Return default company info when research fails or company is unknown

        Returns:
            dict with default values
        """
        return {
            "company_industry_type": "Not available",
            "organization_size": "Not available",
            "market_cap": "Not available",
            "company_description": "Company information not available"
        }


# Convenience function
def research_company(company_name: str) -> Dict:
    """
    Convenience function to research a single company

    Args:
        company_name: Name of the company

    Returns:
        dict with company information
    """
    researcher = CompanyResearcher()
    return researcher.research_company(company_name)


# Testing function
def test_company_research():
    print("TESTING COMPANY RESEARCH")
    print("="*60)

    # Test companies
    test_companies = [
        "HDFC Bank",
        "Tata Consultancy Services",
        "Reliance Industries",
        "Google",
        "Unknown Startup XYZ"
    ]

    researcher = CompanyResearcher()

    for company in test_companies:
        print(f"\nResearching: {company}")
        print("-" * 60)
        result = researcher.research_company(company)
        print(json.dumps(result, indent=2))

    print("\n" + "="*60)
    print("Testing parallel research...")
    print("="*60)

    results = researcher.research_companies_parallel(test_companies[:3])
    for company, result in zip(test_companies[:3], results):
        print(f"\n{company}:")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    test_company_research()