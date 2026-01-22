"""
Job Matcher Module
Matches resume skills with job requirements and calculates compatibility scores
"""

import re
from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class JobMatcher:
    """Match resumes with job descriptions and calculate fit scores"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
    
    def parse_job_description(self, job_text: str) -> Dict:
        """
        Parse job description and extract requirements
        
        Args:
            job_text: Job description text
            
        Returns:
            Dictionary with extracted job requirements
        """
        job_data = {
            'raw_text': job_text,
            'required_skills': self._extract_required_skills(job_text),
            'preferred_skills': self._extract_preferred_skills(job_text),
            'experience_required': self._extract_experience_requirement(job_text),
            'education_required': self._extract_education_requirement(job_text),
            'job_title': self._extract_job_title(job_text)
        }
        
        return job_data
    
    def _extract_required_skills(self, text: str) -> List[str]:
        """Extract required skills from job description"""
        # Look for "required skills" section
        required_section = self._extract_section(text, ['required', 'requirements', 'must have'])
        
        if not required_section:
            return []
        
        # Extract skills (simple keyword extraction)
        skills = []
        skill_patterns = [
            r'\b(python|java|javascript|c\+\+|ruby|php)\b',
            r'\b(sql|mysql|postgresql|mongodb)\b',
            r'\b(aws|azure|gcp|docker|kubernetes)\b',
            r'\b(react|angular|vue|django|flask|spring)\b',
            r'\b(machine learning|deep learning|nlp|ai)\b',
            r'\b(git|jira|agile|scrum)\b'
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, required_section, re.IGNORECASE)
            skills.extend(matches)
        
        return list(set(skills))
    
    def _extract_preferred_skills(self, text: str) -> List[str]:
        """Extract preferred/nice-to-have skills"""
        preferred_section = self._extract_section(text, ['preferred', 'nice to have', 'plus'])
        
        if not preferred_section:
            return []
        
        # Similar extraction as required skills
        skills = []
        # Add extraction logic here
        
        return skills
    
    def _extract_section(self, text: str, keywords: List[str]) -> str:
        """Extract a specific section from text based on keywords"""
        text_lower = text.lower()
        
        for keyword in keywords:
            pattern = rf'{keyword}[:\s]+(.*?)(?=\n\n|\Z)'
            match = re.search(pattern, text_lower, re.DOTALL)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_experience_requirement(self, text: str) -> int:
        """Extract required years of experience"""
        patterns = [
            r'(\d+)\+?\s*years?\s+of\s+experience',
            r'(\d+)\+?\s*years?\s+experience',
            r'experience[:\s]+(\d+)\+?\s*years?'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 0
    
    def _extract_education_requirement(self, text: str) -> str:
        """Extract education requirement"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['phd', 'doctorate']):
            return 'PhD'
        elif any(word in text_lower for word in ['master', 'ms', 'mba']):
            return 'Masters'
        elif any(word in text_lower for word in ['bachelor', 'bs', 'ba']):
            return 'Bachelors'
        else:
            return 'Not Specified'
    
    def _extract_job_title(self, text: str) -> str:
        """Extract job title (usually first line or after 'position:')"""
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 100:
                # Check if it looks like a job title
                if any(word in line.lower() for word in ['engineer', 'developer', 'scientist', 'analyst', 'manager']):
                    return line
        
        return "Position"
    
    def calculate_match_score(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        Calculate comprehensive match score between resume and job
        
        Args:
            resume_data: Parsed resume data with skills
            job_data: Parsed job description data
            
        Returns:
            Dictionary with detailed match scores
        """
        # Extract skills from both
        resume_skills = set(resume_data.get('technical_skills', []))
        required_skills = set([s.lower() for s in job_data.get('required_skills', [])])
        
        # Calculate skill match
        skill_matches = resume_skills.intersection(required_skills) if required_skills else set()
        skill_score = (len(skill_matches) / len(required_skills) * 100) if required_skills else 50
        
        # Calculate experience match
        resume_exp = resume_data.get('experience_years', 0)
        required_exp = job_data.get('experience_required', 0)
        exp_score = min(100, (resume_exp / required_exp * 100)) if required_exp > 0 else 100
        
        # Calculate education match
        edu_levels = {'Not Specified': 0, 'Associate/Diploma': 1, 'Bachelors': 2, 'Masters': 3, 'PhD': 4}
        resume_edu = resume_data.get('education_level', 'Not Specified')
        required_edu = job_data.get('education_required', 'Not Specified')
        
        resume_edu_level = edu_levels.get(resume_edu, 0)
        required_edu_level = edu_levels.get(required_edu, 0)
        
        edu_score = 100 if resume_edu_level >= required_edu_level else (resume_edu_level / required_edu_level * 100)
        
        # Calculate text similarity using TF-IDF
        text_score = self.calculate_text_similarity(
            resume_data.get('cleaned_text', ''),
            job_data.get('raw_text', '')
        )
        
        # Weighted overall score
        overall_score = (
            skill_score * 0.40 +      # 40% weight on skills
            exp_score * 0.25 +         # 25% weight on experience
            edu_score * 0.15 +         # 15% weight on education
            text_score * 0.20          # 20% weight on text similarity
        )
        
        return {
            'overall_score': round(overall_score, 2),
            'skill_score': round(skill_score, 2),
            'experience_score': round(exp_score, 2),
            'education_score': round(edu_score, 2),
            'text_similarity': round(text_score, 2),
            'matched_skills': list(skill_matches),
            'match_details': {
                'skills_matched': len(skill_matches),
                'skills_required': len(required_skills),
                'experience_years': resume_exp,
                'experience_required': required_exp,
                'education_level': resume_edu,
                'education_required': required_edu
            }
        }
    
    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts using TF-IDF
        
        Args:
            text1: First text (resume)
            text2: Second text (job description)
            
        Returns:
            Similarity score (0-100)
        """
        if not text1 or not text2:
            return 0.0
        
        try:
            # Fit and transform texts
            tfidf_matrix = self.vectorizer.fit_transform([text1, text2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return round(similarity * 100, 2)
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def rank_candidates(self, candidates: List[Dict], job_data: Dict) -> List[Tuple[Dict, Dict]]:
        """
        Rank multiple candidates for a job
        
        Args:
            candidates: List of candidate resume data
            job_data: Job description data
            
        Returns:
            List of (candidate, score_data) tuples sorted by overall score
        """
        ranked = []
        
        for candidate in candidates:
            score_data = self.calculate_match_score(candidate, job_data)
            ranked.append((candidate, score_data))
        
        # Sort by overall score (descending)
        ranked.sort(key=lambda x: x[1]['overall_score'], reverse=True)
        
        return ranked
    
    def get_match_category(self, score: float) -> str:
        """
        Categorize match score
        
        Args:
            score: Overall match score
            
        Returns:
            Match category string
        """
        if score >= 80:
            return "Excellent Match"
        elif score >= 65:
            return "Good Match"
        elif score >= 50:
            return "Moderate Match"
        else:
            return "Poor Match"
    
    def get_recommendation(self, score_data: Dict) -> str:
        """
        Generate hiring recommendation based on scores
        
        Args:
            score_data: Dictionary with match scores
            
        Returns:
            Recommendation string
        """
        overall = score_data['overall_score']
        skill = score_data['skill_score']
        exp = score_data['experience_score']
        
        if overall >= 80 and skill >= 75:
            return "STRONGLY RECOMMENDED - Excellent fit for the role"
        elif overall >= 65 and skill >= 60:
            return "RECOMMENDED - Good candidate, consider for interview"
        elif overall >= 50:
            return "CONSIDER - May need some training or development"
        else:
            return "NOT RECOMMENDED - Insufficient match with requirements"


# Example usage
if __name__ == "__main__":
    matcher = JobMatcher()
    
    # Sample job description
    job_text = """
    Senior Software Engineer - Machine Learning
    
    We are seeking a talented Senior Software Engineer with expertise in Machine Learning.
    
    Required Skills:
    - 5+ years of experience in software development
    - Strong proficiency in Python and Java
    - Experience with machine learning frameworks (TensorFlow, scikit-learn)
    - Knowledge of SQL and NoSQL databases
    - Experience with cloud platforms (AWS or Azure)
    
    Education:
    - Bachelor's degree in Computer Science or related field
    
    Preferred Skills:
    - Master's degree
    - Experience with Docker and Kubernetes
    - Knowledge of NLP
    """
    
    # Sample resume data
    resume_data = {
        'cleaned_text': 'Software Engineer with 6 years experience in Python Machine Learning',
        'technical_skills': ['python', 'java', 'tensorflow', 'scikit-learn', 'aws', 'sql', 'docker'],
        'experience_years': 6,
        'education_level': 'Bachelors'
    }
    
    # Parse job and calculate match
    job_data = matcher.parse_job_description(job_text)
    score_data = matcher.calculate_match_score(resume_data, job_data)
    
    print("=== Job Matcher Test ===")
    print(f"\nJob Title: {job_data['job_title']}")
    print(f"Required Skills: {job_data['required_skills']}")
    print(f"Experience Required: {job_data['experience_required']} years")
    
    print(f"\n--- Match Scores ---")
    print(f"Overall Score: {score_data['overall_score']}%")
    print(f"Skill Match: {score_data['skill_score']}%")
    print(f"Experience Match: {score_data['experience_score']}%")
    print(f"Education Match: {score_data['education_score']}%")
    print(f"Text Similarity: {score_data['text_similarity']}%")
    
    print(f"\nMatched Skills: {', '.join(score_data['matched_skills'])}")
    print(f"Category: {matcher.get_match_category(score_data['overall_score'])}")
    print(f"\nRecommendation: {matcher.get_recommendation(score_data)}")
