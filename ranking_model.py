"""
Ranking Model Module
Advanced ranking algorithms for candidate scoring and prioritization
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class CandidateScore:
    """Data class for candidate scoring"""
    name: str
    overall_score: float
    skill_score: float
    experience_score: float
    education_score: float
    text_similarity: float
    rank: int
    percentile: float
    recommendation: str


class RankingModel:
    """Advanced ranking model for candidate evaluation"""
    
    def __init__(self, weights: Dict[str, float] = None):
        """
        Initialize ranking model with custom weights
        
        Args:
            weights: Dictionary of scoring weights
        """
        # Default weights
        self.weights = weights or {
            'skills': 0.40,
            'experience': 0.25,
            'education': 0.15,
            'text_similarity': 0.20
        }
        
        # Validate weights sum to 1.0
        total = sum(self.weights.values())
        if not np.isclose(total, 1.0):
            raise ValueError(f"Weights must sum to 1.0, got {total}")
    
    def calculate_weighted_score(self, scores: Dict[str, float]) -> float:
        """
        Calculate weighted overall score
        
        Args:
            scores: Dictionary with individual scores
            
        Returns:
            Weighted overall score
        """
        weighted_score = (
            scores.get('skill_score', 0) * self.weights['skills'] +
            scores.get('experience_score', 0) * self.weights['experience'] +
            scores.get('education_score', 0) * self.weights['education'] +
            scores.get('text_similarity', 0) * self.weights['text_similarity']
        )
        
        return round(weighted_score, 2)
    
    def rank_candidates(self, candidates: List[Dict]) -> List[CandidateScore]:
        """
        Rank candidates based on their scores
        
        Args:
            candidates: List of candidate data with scores
            
        Returns:
            List of CandidateScore objects sorted by rank
        """
        # Calculate overall scores for all candidates
        candidate_scores = []
        
        for candidate in candidates:
            overall = candidate.get('overall_score', 0)
            
            candidate_scores.append({
                'name': candidate.get('name', 'Unknown'),
                'overall_score': overall,
                'skill_score': candidate.get('skill_score', 0),
                'experience_score': candidate.get('experience_score', 0),
                'education_score': candidate.get('education_score', 0),
                'text_similarity': candidate.get('text_similarity', 0)
            })
        
        # Sort by overall score (descending)
        candidate_scores.sort(key=lambda x: x['overall_score'], reverse=True)
        
        # Assign ranks and percentiles
        ranked_candidates = []
        total_candidates = len(candidate_scores)
        
        for i, candidate in enumerate(candidate_scores):
            rank = i + 1
            percentile = ((total_candidates - rank) / total_candidates) * 100
            
            recommendation = self._get_recommendation(
                candidate['overall_score'],
                candidate['skill_score'],
                rank,
                total_candidates
            )
            
            ranked_candidates.append(CandidateScore(
                name=candidate['name'],
                overall_score=candidate['overall_score'],
                skill_score=candidate['skill_score'],
                experience_score=candidate['experience_score'],
                education_score=candidate['education_score'],
                text_similarity=candidate['text_similarity'],
                rank=rank,
                percentile=round(percentile, 1),
                recommendation=recommendation
            ))
        
        return ranked_candidates
    
    def _get_recommendation(self, overall: float, skill: float, rank: int, total: int) -> str:
        """Generate recommendation based on scores and rank"""
        if overall >= 80 and skill >= 75:
            return "STRONGLY RECOMMENDED"
        elif overall >= 65 and skill >= 60:
            return "RECOMMENDED"
        elif overall >= 50:
            return "CONSIDER"
        else:
            return "NOT RECOMMENDED"
    
    def get_top_candidates(self, ranked_candidates: List[CandidateScore], n: int = 5) -> List[CandidateScore]:
        """
        Get top N candidates
        
        Args:
            ranked_candidates: List of ranked candidates
            n: Number of top candidates to return
            
        Returns:
            List of top N candidates
        """
        return ranked_candidates[:n]
    
    def filter_by_threshold(self, ranked_candidates: List[CandidateScore], threshold: float = 50.0) -> List[CandidateScore]:
        """
        Filter candidates by minimum score threshold
        
        Args:
            ranked_candidates: List of ranked candidates
            threshold: Minimum overall score
            
        Returns:
            Filtered list of candidates
        """
        return [c for c in ranked_candidates if c.overall_score >= threshold]
    
    def get_statistics(self, ranked_candidates: List[CandidateScore]) -> Dict:
        """
        Calculate statistics for candidate pool
        
        Args:
            ranked_candidates: List of ranked candidates
            
        Returns:
            Dictionary with statistics
        """
        if not ranked_candidates:
            return {}
        
        scores = [c.overall_score for c in ranked_candidates]
        
        return {
            'total_candidates': len(ranked_candidates),
            'mean_score': round(np.mean(scores), 2),
            'median_score': round(np.median(scores), 2),
            'std_deviation': round(np.std(scores), 2),
            'min_score': round(min(scores), 2),
            'max_score': round(max(scores), 2),
            'strongly_recommended': len([c for c in ranked_candidates if c.recommendation == "STRONGLY RECOMMENDED"]),
            'recommended': len([c for c in ranked_candidates if c.recommendation == "RECOMMENDED"]),
            'consider': len([c for c in ranked_candidates if c.recommendation == "CONSIDER"]),
            'not_recommended': len([c for c in ranked_candidates if c.recommendation == "NOT RECOMMENDED"])
        }
    
    def compare_candidates(self, candidate1: CandidateScore, candidate2: CandidateScore) -> Dict:
        """
        Compare two candidates side by side
        
        Args:
            candidate1: First candidate
            candidate2: Second candidate
            
        Returns:
            Comparison dictionary
        """
        return {
            'candidate1': {
                'name': candidate1.name,
                'rank': candidate1.rank,
                'overall_score': candidate1.overall_score,
                'recommendation': candidate1.recommendation
            },
            'candidate2': {
                'name': candidate2.name,
                'rank': candidate2.rank,
                'overall_score': candidate2.overall_score,
                'recommendation': candidate2.recommendation
            },
            'score_difference': abs(candidate1.overall_score - candidate2.overall_score),
            'better_candidate': candidate1.name if candidate1.overall_score > candidate2.overall_score else candidate2.name
        }
    
    def create_ranking_report(self, ranked_candidates: List[CandidateScore]) -> str:
        """
        Create a text report of candidate rankings
        
        Args:
            ranked_candidates: List of ranked candidates
            
        Returns:
            Formatted report string
        """
        report = "=" * 80 + "\n"
        report += "CANDIDATE RANKING REPORT\n"
        report += "=" * 80 + "\n\n"
        
        # Statistics
        stats = self.get_statistics(ranked_candidates)
        report += f"Total Candidates: {stats['total_candidates']}\n"
        report += f"Mean Score: {stats['mean_score']}%\n"
        report += f"Median Score: {stats['median_score']}%\n"
        report += f"Score Range: {stats['min_score']}% - {stats['max_score']}%\n\n"
        
        # Recommendations breakdown
        report += "Recommendations Breakdown:\n"
        report += f"  Strongly Recommended: {stats['strongly_recommended']}\n"
        report += f"  Recommended: {stats['recommended']}\n"
        report += f"  Consider: {stats['consider']}\n"
        report += f"  Not Recommended: {stats['not_recommended']}\n\n"
        
        report += "=" * 80 + "\n"
        report += "TOP CANDIDATES\n"
        report += "=" * 80 + "\n\n"
        
        # Top candidates
        for candidate in ranked_candidates[:10]:  # Top 10
            report += f"Rank #{candidate.rank} - {candidate.name}\n"
            report += f"  Overall Score: {candidate.overall_score}%\n"
            report += f"  Skill Score: {candidate.skill_score}%\n"
            report += f"  Experience Score: {candidate.experience_score}%\n"
            report += f"  Percentile: {candidate.percentile}th\n"
            report += f"  Recommendation: {candidate.recommendation}\n"
            report += "-" * 80 + "\n"
        
        return report


# Example usage
if __name__ == "__main__":
    # Sample candidate data
    candidates = [
        {
            'name': 'Alice Johnson',
            'overall_score': 85.5,
            'skill_score': 90,
            'experience_score': 80,
            'education_score': 85,
            'text_similarity': 82
        },
        {
            'name': 'Bob Smith',
            'overall_score': 72.3,
            'skill_score': 70,
            'experience_score': 75,
            'education_score': 70,
            'text_similarity': 68
        },
        {
            'name': 'Carol Davis',
            'overall_score': 91.2,
            'skill_score': 95,
            'experience_score': 90,
            'education_score': 88,
            'text_similarity': 87
        },
        {
            'name': 'David Wilson',
            'overall_score': 58.7,
            'skill_score': 55,
            'experience_score': 60,
            'education_score': 65,
            'text_similarity': 52
        },
        {
            'name': 'Eve Martinez',
            'overall_score': 78.9,
            'skill_score': 80,
            'experience_score': 75,
            'education_score': 80,
            'text_similarity': 76
        }
    ]
    
    # Create ranking model
    model = RankingModel()
    
    # Rank candidates
    ranked = model.rank_candidates(candidates)
    
    print("=== Ranking Model Test ===\n")
    
    # Display rankings
    for candidate in ranked:
        print(f"Rank #{candidate.rank}: {candidate.name}")
        print(f"  Score: {candidate.overall_score}% (Percentile: {candidate.percentile}th)")
        print(f"  Recommendation: {candidate.recommendation}\n")
    
    # Statistics
    stats = model.get_statistics(ranked)
    print(f"\n--- Statistics ---")
    print(f"Mean Score: {stats['mean_score']}%")
    print(f"Median Score: {stats['median_score']}%")
    print(f"Strongly Recommended: {stats['strongly_recommended']} candidates")
    
    # Top candidates
    top_3 = model.get_top_candidates(ranked, 3)
    print(f"\n--- Top 3 Candidates ---")
    for i, candidate in enumerate(top_3, 1):
        print(f"{i}. {candidate.name} - {candidate.overall_score}%")
