"""
Resume Parser Module
Extracts and cleans text from various resume formats (PDF, DOCX, TXT)
"""

import re
import os
from typing import Dict, List, Optional
import docx
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


class ResumeParser:
    """Parse and extract text from resumes in various formats"""
    
    def __init__(self):
        self.supported_formats = ['.txt', '.pdf', '.docx']
    
    def parse_resume(self, file_path: str) -> Dict:
        """
        Parse a resume file and extract structured information
        
        Args:
            file_path: Path to the resume file
            
        Returns:
            Dictionary containing parsed resume data
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        # Extract text based on file type
        if file_ext == '.txt':
            raw_text = self._parse_txt(file_path)
        elif file_ext == '.pdf':
            raw_text = self._parse_pdf(file_path)
        elif file_ext == '.docx':
            raw_text = self._parse_docx(file_path)
        else:
            raw_text = ""
        
        # Clean and structure the text
        cleaned_text = self.clean_text(raw_text)
        
        # Extract structured information
        resume_data = {
            'raw_text': raw_text,
            'cleaned_text': cleaned_text,
            'email': self.extract_email(raw_text),
            'phone': self.extract_phone(raw_text),
            'name': self.extract_name(raw_text),
            'file_path': file_path
        }
        
        return resume_data
    
    def _parse_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    
    def _parse_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        if PyPDF2 is None:
            return "PDF parsing not available. Install PyPDF2."
        
        try:
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            return f"Error parsing PDF: {str(e)}"
    
    def _parse_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            return f"Error parsing DOCX: {str(e)}"
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize resume text
        
        Args:
            text: Raw resume text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\.\,\@\+\-\(\)\/\#]', '', text)
        
        # Normalize whitespace
        text = text.strip()
        
        return text
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        # Match various phone formats
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\d{10}'
        ]
        
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                return phones[0]
        
        return None
    
    def extract_name(self, text: str) -> Optional[str]:
        """
        Extract candidate name (usually first 1-2 lines)
        This is a simple heuristic - can be improved with NER
        """
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            # Name is likely 2-4 words, capitalized, without numbers
            if (2 <= len(line.split()) <= 4 and 
                line[0].isupper() and 
                not any(char.isdigit() for char in line) and
                '@' not in line):
                return line
        
        return None
    
    def extract_sections(self, text: str) -> Dict[str, str]:
        """
        Extract common resume sections (Education, Experience, Skills, etc.)
        
        Args:
            text: Resume text
            
        Returns:
            Dictionary with section names as keys and content as values
        """
        sections = {}
        
        # Common section headers
        section_keywords = [
            'education', 'experience', 'work experience', 'employment',
            'skills', 'technical skills', 'projects', 'certifications',
            'achievements', 'summary', 'objective', 'languages'
        ]
        
        # Split text into lines
        lines = text.split('\n')
        current_section = 'header'
        current_content = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if this line is a section header
            is_section = False
            for keyword in section_keywords:
                if keyword in line_lower and len(line_lower) < 50:
                    # Save previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content)
                    
                    # Start new section
                    current_section = keyword
                    current_content = []
                    is_section = True
                    break
            
            if not is_section:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def parse_multiple_resumes(self, file_paths: List[str]) -> List[Dict]:
        """
        Parse multiple resume files
        
        Args:
            file_paths: List of resume file paths
            
        Returns:
            List of parsed resume data dictionaries
        """
        resumes = []
        for file_path in file_paths:
            try:
                resume_data = self.parse_resume(file_path)
                resumes.append(resume_data)
            except Exception as e:
                print(f"Error parsing {file_path}: {str(e)}")
                resumes.append({
                    'file_path': file_path,
                    'error': str(e)
                })
        
        return resumes


# Example usage
if __name__ == "__main__":
    parser = ResumeParser()
    
    # Test with a sample text
    sample_text = """
    John Doe
    john.doe@email.com | (555) 123-4567
    
    PROFESSIONAL SUMMARY
    Software Engineer with 5 years of experience in Python and machine learning.
    
    SKILLS
    Python, Java, Machine Learning, TensorFlow, scikit-learn, SQL
    
    EXPERIENCE
    Senior Software Engineer - Tech Corp (2020-Present)
    - Developed ML models for customer segmentation
    - Built data pipelines using Python and SQL
    
    EDUCATION
    BS Computer Science - University XYZ (2018)
    """
    
    cleaned = parser.clean_text(sample_text)
    email = parser.extract_email(sample_text)
    phone = parser.extract_phone(sample_text)
    name = parser.extract_name(sample_text)
    
    print("=== Resume Parser Test ===")
    print(f"Email: {email}")
    print(f"Phone: {phone}")
    print(f"Name: {name}")
    print(f"\nCleaned Text Length: {len(cleaned)} characters")
