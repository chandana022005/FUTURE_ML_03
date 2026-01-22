"""
Skill Extractor Module
Extracts technical skills, soft skills, and qualifications from resume text using NLP
"""

import re
from typing import Dict, List, Set
import string


class SkillExtractor:
    """Extract skills and qualifications from resume text"""
    
    def __init__(self):
        # Comprehensive skill database
        self.technical_skills = self._load_technical_skills()
        self.soft_skills = self._load_soft_skills()
        self.certifications = self._load_certifications()
        self.education_degrees = self._load_education_degrees()
    
    def _load_technical_skills(self) -> Set[str]:
        """Load comprehensive list of technical skills"""
        skills = {
            # Programming Languages
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift',
            'kotlin', 'go', 'rust', 'typescript', 'r', 'matlab', 'scala', 'perl',
            
            # Web Technologies
            'html', 'css', 'react', 'angular', 'vue', 'node.js', 'express',
            'django', 'flask', 'spring', 'asp.net', 'jquery', 'bootstrap',
            'sass', 'webpack', 'next.js', 'nuxt.js',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'oracle', 'redis',
            'cassandra', 'dynamodb', 'sqlite', 'mariadb', 'elasticsearch',
            
            # Machine Learning & AI
            'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'keras',
            'scikit-learn', 'nlp', 'computer vision', 'neural networks',
            'artificial intelligence', 'data science', 'pandas', 'numpy',
            'opencv', 'spacy', 'nltk', 'transformers', 'bert', 'gpt',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'ci/cd',
            'terraform', 'ansible', 'git', 'github', 'gitlab', 'bitbucket',
            'linux', 'unix', 'bash', 'shell scripting',
            
            # Data Engineering
            'spark', 'hadoop', 'airflow', 'kafka', 'etl', 'data warehousing',
            'data pipeline', 'big data', 'hive', 'presto',
            
            # Other Technologies
            'rest api', 'graphql', 'microservices', 'agile', 'scrum',
            'jira', 'confluence', 'power bi', 'tableau', 'excel',
            'salesforce', 'sap', 'erp', 'crm'
        }
        
        return skills
    
    def _load_soft_skills(self) -> Set[str]:
        """Load list of soft skills"""
        skills = {
            'leadership', 'communication', 'teamwork', 'problem solving',
            'critical thinking', 'time management', 'adaptability',
            'collaboration', 'creativity', 'attention to detail',
            'analytical', 'interpersonal', 'organizational',
            'project management', 'presentation', 'negotiation',
            'conflict resolution', 'decision making', 'strategic thinking'
        }
        
        return skills
    
    def _load_certifications(self) -> Set[str]:
        """Load list of common certifications"""
        certs = {
            'aws certified', 'azure certified', 'gcp certified',
            'pmp', 'cissp', 'ccna', 'mcse', 'comptia',
            'certified scrum master', 'csm', 'six sigma',
            'itil', 'ceh', 'cisa', 'cism', 'ckad', 'cka'
        }
        
        return certs
    
    def _load_education_degrees(self) -> Set[str]:
        """Load list of educational degrees"""
        degrees = {
            'bachelor', 'master', 'phd', 'mba', 'bs', 'ms', 'ba', 'ma',
            'btech', 'mtech', 'be', 'me', 'bca', 'mca',
            'computer science', 'engineering', 'information technology',
            'data science', 'software engineering', 'mathematics'
        }
        
        return degrees
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """
        Extract all types of skills from resume text
        
        Args:
            text: Resume text
            
        Returns:
            Dictionary with categorized skills
        """
        text_lower = text.lower()
        
        # Extract different skill types
        technical = self._find_skills(text_lower, self.technical_skills)
        soft = self._find_skills(text_lower, self.soft_skills)
        certs = self._find_skills(text_lower, self.certifications)
        education = self._find_skills(text_lower, self.education_degrees)
        
        # Extract experience years
        experience_years = self.extract_experience_years(text)
        
        return {
            'technical_skills': sorted(list(technical)),
            'soft_skills': sorted(list(soft)),
            'certifications': sorted(list(certs)),
            'education': sorted(list(education)),
            'experience_years': experience_years,
            'total_skills': len(technical) + len(soft)
        }
    
    def _find_skills(self, text: str, skill_set: Set[str]) -> Set[str]:
        """
        Find skills from a skill set in the text
        
        Args:
            text: Text to search in (lowercase)
            skill_set: Set of skills to search for
            
        Returns:
            Set of found skills
        """
        found_skills = set()
        
        for skill in skill_set:
            # Use word boundaries for exact matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text):
                found_skills.add(skill)
        
        return found_skills
    
    def extract_experience_years(self, text: str) -> int:
        """
        Extract years of experience from resume text
        
        Args:
            text: Resume text
            
        Returns:
            Number of years of experience
        """
        # Patterns to match experience mentions
        patterns = [
            r'(\d+)\+?\s*years?\s+of\s+experience',
            r'experience\s+of\s+(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s+experience',
        ]
        
        years = []
        text_lower = text.lower()
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            years.extend([int(m) for m in matches])
        
        return max(years) if years else 0
    
    def extract_education_level(self, text: str) -> str:
        """
        Determine highest education level
        
        Args:
            text: Resume text
            
        Returns:
            Education level string
        """
        text_lower = text.lower()
        
        if any(degree in text_lower for degree in ['phd', 'doctorate', 'ph.d']):
            return 'PhD'
        elif any(degree in text_lower for degree in ['master', 'ms', 'ma', 'mba', 'mtech', 'mca']):
            return 'Masters'
        elif any(degree in text_lower for degree in ['bachelor', 'bs', 'ba', 'btech', 'be', 'bca']):
            return 'Bachelors'
        elif any(degree in text_lower for degree in ['associate', 'diploma']):
            return 'Associate/Diploma'
        else:
            return 'Not Specified'
    
    def extract_programming_languages(self, text: str) -> List[str]:
        """Extract specifically programming languages"""
        prog_langs = {
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php',
            'swift', 'kotlin', 'go', 'rust', 'typescript', 'r', 'scala'
        }
        
        return sorted(list(self._find_skills(text.lower(), prog_langs)))
    
    def extract_frameworks(self, text: str) -> List[str]:
        """Extract frameworks and libraries"""
        frameworks = {
            'react', 'angular', 'vue', 'django', 'flask', 'spring',
            'tensorflow', 'pytorch', 'scikit-learn', 'keras',
            'express', 'node.js', 'asp.net', 'jquery'
        }
        
        return sorted(list(self._find_skills(text.lower(), frameworks)))
    
    def calculate_skill_score(self, resume_skills: Dict, job_skills: List[str]) -> float:
        """
        Calculate how well resume skills match job requirements
        
        Args:
            resume_skills: Dictionary of extracted resume skills
            job_skills: List of required job skills
            
        Returns:
            Match score (0-100)
        """
        if not job_skills:
            return 0.0
        
        # Get all resume skills (technical + soft)
        all_resume_skills = set(resume_skills.get('technical_skills', [])) | \
                           set(resume_skills.get('soft_skills', []))
        
        # Convert job skills to lowercase
        job_skills_lower = [skill.lower() for skill in job_skills]
        
        # Count matches
        matches = sum(1 for skill in job_skills_lower if skill in all_resume_skills)
        
        # Calculate percentage
        score = (matches / len(job_skills)) * 100
        
        return round(score, 2)
    
    def get_skill_categories(self, skills: List[str]) -> Dict[str, List[str]]:
        """
        Categorize a list of skills
        
        Args:
            skills: List of skill names
            
        Returns:
            Dictionary with categorized skills
        """
        categories = {
            'programming': [],
            'frameworks': [],
            'databases': [],
            'cloud': [],
            'tools': [],
            'soft_skills': []
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            
            if skill_lower in {'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php'}:
                categories['programming'].append(skill)
            elif skill_lower in {'react', 'angular', 'django', 'flask', 'spring', 'tensorflow'}:
                categories['frameworks'].append(skill)
            elif skill_lower in {'sql', 'mysql', 'postgresql', 'mongodb', 'oracle', 'redis'}:
                categories['databases'].append(skill)
            elif skill_lower in {'aws', 'azure', 'gcp', 'docker', 'kubernetes'}:
                categories['cloud'].append(skill)
            elif skill_lower in self.soft_skills:
                categories['soft_skills'].append(skill)
            else:
                categories['tools'].append(skill)
        
        return categories


# Example usage
if __name__ == "__main__":
    extractor = SkillExtractor()
    
    sample_text = """
    John Doe - Senior Software Engineer
    5 years of experience in software development
    
    TECHNICAL SKILLS:
    Programming: Python, Java, JavaScript, C++
    Frameworks: Django, React, TensorFlow, scikit-learn
    Databases: MySQL, PostgreSQL, MongoDB
    Cloud: AWS, Docker, Kubernetes
    Tools: Git, Jenkins, JIRA
    
    SOFT SKILLS:
    Leadership, Communication, Problem Solving, Teamwork
    
    EDUCATION:
    Master of Science in Computer Science
    Bachelor of Technology in Information Technology
    
    CERTIFICATIONS:
    AWS Certified Solutions Architect
    Certified Scrum Master
    """
    
    skills = extractor.extract_skills(sample_text)
    
    print("=== Skill Extractor Test ===")
    print(f"\nTechnical Skills ({len(skills['technical_skills'])}):")
    print(", ".join(skills['technical_skills']))
    
    print(f"\nSoft Skills ({len(skills['soft_skills'])}):")
    print(", ".join(skills['soft_skills']))
    
    print(f"\nCertifications ({len(skills['certifications'])}):")
    print(", ".join(skills['certifications']))
    
    print(f"\nEducation: {skills['education']}")
    print(f"Experience: {skills['experience_years']} years")
    print(f"Total Skills: {skills['total_skills']}")
