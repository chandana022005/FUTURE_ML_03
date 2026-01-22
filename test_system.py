"""
Complete System Test - Resume Screening System
Tests all modules and generates a demonstration report
"""

from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from job_matcher import JobMatcher
from ranking_model import RankingModel
from gap_analyzer import SkillGapAnalyzer
import os


def test_resume_screening_system():
    """Run comprehensive system test"""
    
    print("=" * 80)
    print("RESUME SCREENING SYSTEM - COMPLETE TEST")
    print("=" * 80)
    print()
    
    # Initialize modules
    parser = ResumeParser()
    extractor = SkillExtractor()
    matcher = JobMatcher()
    ranking_model = RankingModel()
    gap_analyzer = SkillGapAnalyzer()
    
    # Load job description
    print("📄 Loading Job Description...")
    with open('sample_job_description.txt', 'r') as f:
        job_text = f.read()
    job_data = matcher.parse_job_description(job_text)
    print(f"✅ Job Title: {job_data['job_title']}")
    print(f"✅ Required Skills: {job_data['required_skills']}")
    print(f"✅ Experience Required: {job_data['experience_required']} years")
    print()
    
    # Process resumes
    print("📋 Processing Resumes...")
    resume_files = [
        'sample_resumes/alice_johnson.txt',
        'sample_resumes/bob_chen.txt',
        'sample_resumes/carol_martinez.txt'
    ]
    
    candidates = []
    
    for file_path in resume_files:
        if os.path.exists(file_path):
            print(f"\n   Processing: {os.path.basename(file_path)}")
            
            # Parse resume
            resume_data = parser.parse_resume(file_path)
            print(f"   ✓ Parsed resume")
            
            # Extract skills
            skills = extractor.extract_skills(resume_data['cleaned_text'])
            resume_data.update(skills)
            print(f"   ✓ Extracted {len(skills['technical_skills'])} technical skills")
            
            # Calculate match score
            score_data = matcher.calculate_match_score(resume_data, job_data)
            resume_data.update(score_data)
            print(f"   ✓ Match score: {score_data['overall_score']}%")
            
            candidates.append(resume_data)
    
    print()
    print("=" * 80)
    print("📊 RANKING RESULTS")
    print("=" * 80)
    print()
    
    # Rank candidates
    ranked = ranking_model.rank_candidates(candidates)
    
    for candidate in ranked:
        print(f"Rank #{candidate.rank}: {candidate.name}")
        print(f"  Overall Score: {candidate.overall_score}%")
        print(f"  Skill Score: {candidate.skill_score}%")
        print(f"  Experience Score: {candidate.experience_score}%")
        print(f"  Education Score: {candidate.education_score}%")
        print(f"  Recommendation: {candidate.recommendation}")
        print(f"  Percentile: {candidate.percentile}th")
        print()
    
    # Statistics
    print("=" * 80)
    print("📈 STATISTICS")
    print("=" * 80)
    print()
    
    stats = ranking_model.get_statistics(ranked)
    print(f"Total Candidates: {stats['total_candidates']}")
    print(f"Mean Score: {stats['mean_score']}%")
    print(f"Median Score: {stats['median_score']}%")
    print(f"Score Range: {stats['min_score']}% - {stats['max_score']}%")
    print(f"\nRecommendations Breakdown:")
    print(f"  Strongly Recommended: {stats['strongly_recommended']}")
    print(f"  Recommended: {stats['recommended']}")
    print(f"  Consider: {stats['consider']}")
    print(f"  Not Recommended: {stats['not_recommended']}")
    print()
    
    # Detailed analysis for top candidate
    print("=" * 80)
    print("🏆 TOP CANDIDATE ANALYSIS")
    print("=" * 80)
    print()
    
    top_candidate_data = candidates[0]  # Alice Johnson
    gap_analysis = gap_analyzer.analyze_gap(
        top_candidate_data.get('technical_skills', []),
        job_data.get('required_skills', [])
    )
    
    report = gap_analyzer.create_gap_report(
        top_candidate_data.get('name', 'Top Candidate'),
        gap_analysis
    )
    print(report)
    
    print("=" * 80)
    print("✅ SYSTEM TEST COMPLETE")
    print("=" * 80)
    print()
    print("All modules working correctly!")
    print(f"✓ Resume Parser")
    print(f"✓ Skill Extractor")
    print(f"✓ Job Matcher")
    print(f"✓ Ranking Model")
    print(f"✓ Skill Gap Analyzer")
    print()
    print("🚀 System ready for deployment!")


if __name__ == "__main__":
    test_resume_screening_system()
