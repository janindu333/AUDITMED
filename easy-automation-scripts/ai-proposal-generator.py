#!/usr/bin/env python3
"""
AI-Powered Upwork Proposal Generator
Generates personalized proposals using OpenAI GPT
"""

import openai
import json
import os
from datetime import datetime

class ProposalGenerator:
    def __init__(self):
        self.config = self.load_config()
        self.setup_openai()
        
    def load_config(self):
        """Load configuration"""
        config_file = 'proposal_config.json'
        if not os.path.exists(config_file):
            self.create_sample_config()
            print(f"Created {config_file}. Please edit with your details!")
            return None
            
        with open(config_file, 'r') as f:
            return json.load(f)
    
    def create_sample_config(self):
        """Create sample configuration"""
        sample_config = {
            "openai_api_key": "your-openai-api-key-here",
            "your_profile": {
                "name": "Your Name",
                "skills": [
                    "Python Programming",
                    "Web Development",
                    "AI/ML",
                    "Data Analysis"
                ],
                "experience_years": 5,
                "specialties": [
                    "Building scalable web applications",
                    "Machine learning models",
                    "API development"
                ],
                "portfolio_links": [
                    "https://github.com/yourusername",
                    "https://yourportfolio.com"
                ],
                "hourly_rate_range": "$25-50"
            },
            "proposal_style": {
                "tone": "professional",  # professional, friendly, confident
                "length": "medium",      # short, medium, long
                "include_questions": True,
                "include_timeline": True,
                "include_portfolio": True
            }
        }
        
        with open('proposal_config.json', 'w') as f:
            json.dump(sample_config, f, indent=2)
    
    def setup_openai(self):
        """Setup OpenAI client"""
        if not self.config or not self.config.get('openai_api_key'):
            print("❌ Please set your OpenAI API key in proposal_config.json")
            return
            
        openai.api_key = self.config['openai_api_key']
    
    def extract_job_details(self, job_description):
        """Extract key details from job description using AI"""
        prompt = f"""
        Analyze this job posting and extract key information:
        
        Job Description:
        {job_description}
        
        Please extract and return in JSON format:
        - required_skills: list of skills mentioned
        - project_type: type of project (web app, mobile app, etc.)
        - budget_mentioned: any budget information
        - timeline: any timeline mentioned
        - key_requirements: main requirements
        - client_pain_points: what problems they need solved
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"❌ Error analyzing job: {e}")
            return None
    
    def generate_proposal(self, job_description, custom_notes=""):
        """Generate a personalized proposal"""
        if not self.config:
            return "❌ Please configure your settings first!"
        
        # Extract job details
        job_analysis = self.extract_job_details(job_description)
        
        # Build the proposal prompt
        prompt = self.build_proposal_prompt(job_description, job_analysis, custom_notes)
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=800
            )
            
            proposal = response.choices[0].message.content
            
            # Save proposal for reference
            self.save_proposal(proposal, job_description[:100])
            
            return proposal
            
        except Exception as e:
            return f"❌ Error generating proposal: {e}"
    
    def build_proposal_prompt(self, job_description, job_analysis, custom_notes):
        """Build the prompt for proposal generation"""
        profile = self.config['your_profile']
        style = self.config['proposal_style']
        
        prompt = f"""
        Write a compelling Upwork proposal based on the following:

        JOB DESCRIPTION:
        {job_description}

        JOB ANALYSIS:
        {job_analysis}

        MY PROFILE:
        - Name: {profile['name']}
        - Skills: {', '.join(profile['skills'])}
        - Experience: {profile['experience_years']} years
        - Specialties: {', '.join(profile['specialties'])}
        - Rate: {profile['hourly_rate_range']}/hour

        STYLE REQUIREMENTS:
        - Tone: {style['tone']}
        - Length: {style['length']}
        - Include questions: {style['include_questions']}
        - Include timeline: {style['include_timeline']}
        - Include portfolio: {style['include_portfolio']}

        CUSTOM NOTES:
        {custom_notes}

        REQUIREMENTS:
        1. Start with a personalized greeting
        2. Show understanding of their specific needs
        3. Highlight relevant experience
        4. Provide a brief approach/solution
        5. Include 1-2 relevant questions
        6. End with a clear call to action
        7. Keep it under 200 words
        8. Make it sound natural, not robotic
        9. Don't oversell - be confident but humble

        Generate the proposal now:
        """
        
        return prompt
    
    def save_proposal(self, proposal, job_title_snippet):
        """Save proposal for reference"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"proposals/proposal_{timestamp}.txt"
        
        os.makedirs("proposals", exist_ok=True)
        
        with open(filename, 'w') as f:
            f.write(f"Job: {job_title_snippet}\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write("=" * 50 + "\n\n")
            f.write(proposal)
        
        print(f"💾 Proposal saved to {filename}")
    
    def interactive_mode(self):
        """Interactive proposal generation"""
        print("🤖 AI Proposal Generator")
        print("=" * 40)
        
        while True:
            print("\n📝 Paste the job description below (or 'quit' to exit):")
            job_description = ""
            
            # Multi-line input
            while True:
                line = input()
                if line.strip().lower() == 'quit':
                    return
                if line.strip() == '':
                    break
                job_description += line + "\n"
            
            if not job_description.strip():
                continue
            
            print("\n💭 Any custom notes or specific points to mention? (optional):")
            custom_notes = input()
            
            print("\n🔄 Generating proposal...")
            proposal = self.generate_proposal(job_description, custom_notes)
            
            print("\n" + "=" * 50)
            print("📄 GENERATED PROPOSAL:")
            print("=" * 50)
            print(proposal)
            print("=" * 50)
            
            print("\n✅ Proposal generated! Check the 'proposals' folder for saved copy.")

def main():
    """Main function"""
    generator = ProposalGenerator()
    
    if not generator.config:
        print("Please configure your settings in proposal_config.json first!")
        return
    
    generator.interactive_mode()

if __name__ == "__main__":
    main()