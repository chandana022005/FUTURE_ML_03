"""
Generate Results and Save to Output Folder
Creates ranking report and saves to outputs/results/
"""

from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from job_matcher import JobMatcher
from ranking_model import RankingModel
from gap_analyzer import SkillGapAnalyzer
import pandas as pd
import os

def generate_results():
    """Generate and save results to outputs folder"""
    
    print("="*80)
    print("GENERATING RESULTS")
    print("="*80)
    print()
    
    # Initialize modules
    parser = ResumeParser()
    extractor = SkillExtractor()
    matcher = JobMatcher()
    ranking_model = RankingModel()
    gap_analyzer = SkillGapAnalyzer()
    
    # Load job description
    print("📄 Loading job description...")
    with open('sample_job_description.txt', 'r') as f:
        job_text = f.read()
    job_data = matcher.parse_job_description(job_text)
    
    # Process resumes
    print("📋 Processing resumes...")
    resume_files = [
        'sample_resumes/alice_johnson.txt',
        'sample_resumes/bob_chen.txt',
        'sample_resumes/carol_martinez.txt'
    ]
    
    candidates = []
    
    for file_path in resume_files:
        if os.path.exists(file_path):
            resume_data = parser.parse_resume(file_path)
            skills = extractor.extract_skills(resume_data['cleaned_text'])
            resume_data.update(skills)
            resume_data['education_level'] = extractor.extract_education_level(resume_data['cleaned_text'])
            score_data = matcher.calculate_match_score(resume_data, job_data)
            resume_data.update(score_data)
            candidates.append(resume_data)
    
    # Rank candidates
    print("📊 Ranking candidates...")
    ranked = ranking_model.rank_candidates(candidates)
    
    # Create results DataFrame
    results_data = []
    for candidate in ranked:
        # Get matched skills from original candidate data
        matched_skills = ""
        for c in candidates:
            if c['name'] == candidate.name:
                matched_skills = ", ".join(c.get('matched_skills', []))
                break
        
        results_data.append({
            'Rank': f"#{candidate.rank}",
            'Name': candidate.name,
            'Overall Score': f"{candidate.overall_score}%",
            'Skill Score': f"{candidate.skill_score}%",
            'Experience Score': f"{candidate.experience_score}%",
            'Education Score': f"{candidate.education_score}%",
            'Text Similarity': f"{candidate.text_similarity}%",
            'Percentile': f"{candidate.percentile}th",
            'Recommendation': candidate.recommendation,
            'Matched Skills': matched_skills
        })
    
    df_results = pd.DataFrame(results_data)
    
    # Save to CSV
    output_file = 'outputs/results/candidate_rankings.csv'
    df_results.to_csv(output_file, index=False)
    print(f"✅ Saved: {output_file}")
    
    # Generate detailed report for top candidate
    print("📝 Generating detailed analysis...")
    top_candidate = ranked[0]
    top_candidate_data = candidates[0]
    
    gap_analysis = gap_analyzer.analyze_gap(
        top_candidate_data['technical_skills'],
        job_data['required_skills']
    )
    
    # Create detailed report
    report = f"""
{"="*80}
RESUME SCREENING SYSTEM - DETAILED ANALYSIS REPORT
{"="*80}

Generated: January 2026
Job Position: {job_data['job_title']}
Total Candidates: {len(candidates)}

{"="*80}
RANKING SUMMARY
{"="*80}

"""
    
    for i, candidate in enumerate(ranked, 1):
        report += f"\n{i}. {candidate.name}\n"
        report += f"   Overall Score: {candidate.overall_score}%\n"
        report += f"   Recommendation: {candidate.recommendation}\n"
        report += f"   Percentile: {candidate.percentile}th\n"
    
    report += f"\n\n{'='*80}\n"
    report += "STATISTICS\n"
    report += f"{'='*80}\n\n"
    
    stats = ranking_model.get_statistics(ranked)
    report += f"Mean Score: {stats['mean_score']}%\n"
    report += f"Median Score: {stats['median_score']}%\n"
    report += f"Score Range: {stats['min_score']}% - {stats['max_score']}%\n"
    report += f"\nStrongly Recommended: {stats['strongly_recommended']}\n"
    report += f"Recommended: {stats['recommended']}\n"
    report += f"Consider: {stats['consider']}\n"
    report += f"Not Recommended: {stats['not_recommended']}\n"
    
    report += f"\n\n{'='*80}\n"
    report += f"TOP CANDIDATE DETAILED ANALYSIS\n"
    report += f"{'='*80}\n\n"
    
    report += gap_analyzer.create_gap_report(top_candidate.name, gap_analysis)
    
    # Save detailed report
    report_file = 'outputs/results/detailed_analysis_report.txt'
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"✅ Saved: {report_file}")
    
    # Create summary statistics
    summary_data = {
        'Total Candidates': [len(candidates)],
        'Mean Score': [f"{stats['mean_score']}%"],
        'Median Score': [f"{stats['median_score']}%"],
        'Top Score': [f"{stats['max_score']}%"],
        'Strongly Recommended': [stats['strongly_recommended']],
        'Recommended': [stats['recommended']],
        'Consider': [stats['consider']],
        'Not Recommended': [stats['not_recommended']]
    }
    
    df_summary = pd.DataFrame(summary_data)
    summary_file = 'outputs/results/summary_statistics.csv'
    df_summary.to_csv(summary_file, index=False)
    print(f"✅ Saved: {summary_file}")
    
    print()
    print("="*80)
    print("✅ ALL RESULTS GENERATED SUCCESSFULLY!")
    print("="*80)
    print()
    print("Output files created:")
    print("  📊 outputs/results/candidate_rankings.csv")
    print("  📄 outputs/results/detailed_analysis_report.txt")
    print("  📈 outputs/results/summary_statistics.csv")
    print()
    
    return df_results

if __name__ == "__main__":
    results = generate_results()
    print("\n📋 CANDIDATE RANKINGS:")
    print(results.to_string(index=False))
