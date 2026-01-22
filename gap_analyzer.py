"""
Skill Gap Analyzer Module
Identifies missing skills and provides recommendations for candidate development
"""

from typing import Dict, List, Set, Tuple


class SkillGapAnalyzer:
    """Analyze skill gaps between candidates and job requirements"""
    
    def __init__(self):
        self.skill_categories = {
            'critical': [],
            'important': [],
            'preferred': []
        }
    
    def analyze_gap(self, candidate_skills: List[str], required_skills: List[str], 
                    preferred_skills: List[str] = None) -> Dict:
        """
        Analyze skill gaps for a candidate
        
        Args:
            candidate_skills: List of skills the candidate has
            required_skills: List of required skills for the job
            preferred_skills: List of preferred/nice-to-have skills
            
        Returns:
            Dictionary with gap analysis
        """
        # Convert to sets for easy operations
        candidate_set = set([s.lower() for s in candidate_skills])
        required_set = set([s.lower() for s in required_skills])
        preferred_set = set([s.lower() for s in (preferred_skills or [])])
        
        # Find gaps
        critical_gaps = required_set - candidate_set
        preferred_gaps = preferred_set - candidate_set
        
        # Find strengths
        required_matches = required_set & candidate_set
        preferred_matches = preferred_set & candidate_set
        
        # Calculate coverage
        required_coverage = (len(required_matches) / len(required_set) * 100) if required_set else 100
        preferred_coverage = (len(preferred_matches) / len(preferred_set) * 100) if preferred_set else 100
        
        return {
            'critical_gaps': sorted(list(critical_gaps)),
            'preferred_gaps': sorted(list(preferred_gaps)),
            'required_matches': sorted(list(required_matches)),
            'preferred_matches': sorted(list(preferred_matches)),
            'required_coverage': round(required_coverage, 2),
            'preferred_coverage': round(preferred_coverage, 2),
            'total_gaps': len(critical_gaps) + len(preferred_gaps),
            'gap_severity': self._calculate_severity(len(critical_gaps), len(required_set))
        }
    
    def _calculate_severity(self, gaps: int, total: int) -> str:
        """Calculate severity of skill gaps"""
        if total == 0:
            return "None"
        
        gap_percentage = (gaps / total) * 100
        
        if gap_percentage == 0:
            return "None"
        elif gap_percentage <= 20:
            return "Low"
        elif gap_percentage <= 40:
            return "Moderate"
        elif gap_percentage <= 60:
            return "High"
        else:
            return "Critical"
    
    def prioritize_gaps(self, gap_analysis: Dict) -> List[Tuple[str, str]]:
        """
        Prioritize skill gaps by importance
        
        Args:
            gap_analysis: Gap analysis dictionary
            
        Returns:
            List of (skill, priority) tuples
        """
        prioritized = []
        
        # Critical gaps (required skills)
        for skill in gap_analysis['critical_gaps']:
            prioritized.append((skill, 'CRITICAL'))
        
        # Important gaps (preferred skills)
        for skill in gap_analysis['preferred_gaps']:
            prioritized.append((skill, 'IMPORTANT'))
        
        return prioritized
    
    def generate_recommendations(self, gap_analysis: Dict) -> List[str]:
        """
        Generate development recommendations based on gaps
        
        Args:
            gap_analysis: Gap analysis dictionary
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        critical_gaps = gap_analysis['critical_gaps']
        preferred_gaps = gap_analysis['preferred_gaps']
        severity = gap_analysis['gap_severity']
        
        # Overall assessment
        if severity == "None":
            recommendations.append("✅ Candidate meets all required skills")
        elif severity == "Critical":
            recommendations.append("❌ Significant skill gaps identified - extensive training required")
        elif severity == "High":
            recommendations.append("⚠️ Notable skill gaps - training and development needed")
        elif severity == "Moderate":
            recommendations.append("⚡ Some skill gaps - manageable with focused training")
        else:
            recommendations.append("✓ Minor skill gaps - quick upskilling possible")
        
        # Specific recommendations for critical gaps
        if critical_gaps:
            recommendations.append(f"\n🎯 PRIORITY TRAINING AREAS:")
            for skill in critical_gaps[:5]:  # Top 5 critical gaps
                recommendations.append(f"   • {skill.upper()} - Required skill")
        
        # Recommendations for preferred gaps
        if preferred_gaps and len(preferred_gaps) <= 5:
            recommendations.append(f"\n📚 ADDITIONAL DEVELOPMENT:")
            for skill in preferred_gaps:
                recommendations.append(f"   • {skill} - Preferred skill")
        
        # Timeline estimate
        total_gaps = len(critical_gaps) + len(preferred_gaps)
        if total_gaps > 0:
            weeks = self._estimate_training_time(total_gaps)
            recommendations.append(f"\n⏱️ Estimated Training Time: {weeks} weeks")
        
        return recommendations
    
    def _estimate_training_time(self, num_gaps: int) -> int:
        """Estimate training time in weeks based on number of gaps"""
        # Rough estimate: 1-2 weeks per skill
        if num_gaps <= 2:
            return 2
        elif num_gaps <= 5:
            return 4
        elif num_gaps <= 10:
            return 8
        else:
            return 12
    
    def compare_candidates_gaps(self, candidates_gaps: List[Dict]) -> Dict:
        """
        Compare skill gaps across multiple candidates
        
        Args:
            candidates_gaps: List of gap analysis for different candidates
            
        Returns:
            Comparison dictionary
        """
        if not candidates_gaps:
            return {}
        
        comparison = {
            'best_candidate_index': 0,
            'candidates': []
        }
        
        min_gaps = float('inf')
        
        for i, gap_data in enumerate(candidates_gaps):
            total_gaps = gap_data.get('total_gaps', 0)
            
            if total_gaps < min_gaps:
                min_gaps = total_gaps
                comparison['best_candidate_index'] = i
            
            comparison['candidates'].append({
                'index': i,
                'total_gaps': total_gaps,
                'critical_gaps': len(gap_data.get('critical_gaps', [])),
                'required_coverage': gap_data.get('required_coverage', 0),
                'severity': gap_data.get('gap_severity', 'Unknown')
            })
        
        return comparison
    
    def create_gap_report(self, candidate_name: str, gap_analysis: Dict) -> str:
        """
        Create detailed gap analysis report
        
        Args:
            candidate_name: Name of the candidate
            gap_analysis: Gap analysis dictionary
            
        Returns:
            Formatted report string
        """
        report = "=" * 80 + "\n"
        report += f"SKILL GAP ANALYSIS: {candidate_name}\n"
        report += "=" * 80 + "\n\n"
        
        # Coverage summary
        report += "📊 SKILL COVERAGE SUMMARY\n"
        report += "-" * 80 + "\n"
        report += f"Required Skills Coverage: {gap_analysis['required_coverage']}%\n"
        report += f"Preferred Skills Coverage: {gap_analysis['preferred_coverage']}%\n"
        report += f"Gap Severity: {gap_analysis['gap_severity']}\n"
        report += f"Total Skill Gaps: {gap_analysis['total_gaps']}\n\n"
        
        # Strengths
        report += "✅ STRENGTHS (Skills Matched)\n"
        report += "-" * 80 + "\n"
        if gap_analysis['required_matches']:
            report += "Required Skills:\n"
            for skill in gap_analysis['required_matches']:
                report += f"  ✓ {skill}\n"
        if gap_analysis['preferred_matches']:
            report += "\nPreferred Skills:\n"
            for skill in gap_analysis['preferred_matches']:
                report += f"  ✓ {skill}\n"
        report += "\n"
        
        # Gaps
        report += "❌ SKILL GAPS\n"
        report += "-" * 80 + "\n"
        if gap_analysis['critical_gaps']:
            report += "CRITICAL (Required Skills Missing):\n"
            for skill in gap_analysis['critical_gaps']:
                report += f"  ✗ {skill.upper()}\n"
        if gap_analysis['preferred_gaps']:
            report += "\nIMPORTANT (Preferred Skills Missing):\n"
            for skill in gap_analysis['preferred_gaps']:
                report += f"  ✗ {skill}\n"
        report += "\n"
        
        # Recommendations
        report += "💡 RECOMMENDATIONS\n"
        report += "-" * 80 + "\n"
        recommendations = self.generate_recommendations(gap_analysis)
        for rec in recommendations:
            report += f"{rec}\n"
        
        report += "\n" + "=" * 80 + "\n"
        
        return report
    
    def get_gap_visualization_data(self, gap_analysis: Dict) -> Dict:
        """
        Prepare data for visualization
        
        Args:
            gap_analysis: Gap analysis dictionary
            
        Returns:
            Dictionary with visualization data
        """
        return {
            'labels': ['Required Skills', 'Preferred Skills'],
            'matched': [
                len(gap_analysis['required_matches']),
                len(gap_analysis['preferred_matches'])
            ],
            'gaps': [
                len(gap_analysis['critical_gaps']),
                len(gap_analysis['preferred_gaps'])
            ],
            'coverage': [
                gap_analysis['required_coverage'],
                gap_analysis['preferred_coverage']
            ]
        }


# Example usage
if __name__ == "__main__":
    analyzer = SkillGapAnalyzer()
    
    # Sample data
    candidate_skills = [
        'python', 'java', 'sql', 'git', 'docker', 'aws'
    ]
    
    required_skills = [
        'python', 'java', 'sql', 'docker', 'kubernetes', 
        'tensorflow', 'machine learning'
    ]
    
    preferred_skills = [
        'aws', 'azure', 'react', 'nlp'
    ]
    
    # Analyze gaps
    gap_analysis = analyzer.analyze_gap(candidate_skills, required_skills, preferred_skills)
    
    print("=== Skill Gap Analyzer Test ===\n")
    
    print(f"Required Coverage: {gap_analysis['required_coverage']}%")
    print(f"Preferred Coverage: {gap_analysis['preferred_coverage']}%")
    print(f"Gap Severity: {gap_analysis['gap_severity']}")
    print(f"Total Gaps: {gap_analysis['total_gaps']}\n")
    
    print("Critical Gaps (Required Skills Missing):")
    for skill in gap_analysis['critical_gaps']:
        print(f"  • {skill}")
    
    print("\nPreferred Gaps:")
    for skill in gap_analysis['preferred_gaps']:
        print(f"  • {skill}")
    
    print("\n--- Recommendations ---")
    recommendations = analyzer.generate_recommendations(gap_analysis)
    for rec in recommendations:
        print(rec)
    
    print("\n--- Full Report ---")
    report = analyzer.create_gap_report("John Doe", gap_analysis)
    print(report)
