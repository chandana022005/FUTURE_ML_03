"""
Resume Screening System - Main Application
Professional web interface for automated resume screening and candidate ranking
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict
import os
import tempfile

# Import custom modules
from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from job_matcher import JobMatcher
from ranking_model import RankingModel, CandidateScore
from gap_analyzer import SkillGapAnalyzer


# Page configuration
st.set_page_config(
    page_title="Resume Screening System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Main styling */
    .main {
        background-color: #ffffff;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e40af 0%, #3b82f6 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #1e40af;
        font-weight: 600;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
        color: #1e40af;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #1e40af 0%, #3b82f6 100%);
        color: white;
        border: none;
        padding: 0.6rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    /* Score badges */
    .score-excellent {
        background-color: #059669;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .score-good {
        background-color: #3b82f6;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .score-moderate {
        background-color: #f59e0b;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .score-poor {
        background-color: #dc2626;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin: 0.2rem;
    }
    
    /* Cards */
    .candidate-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    /* Skill tags */
    .skill-tag {
        background-color: #e0e7ff;
        color: #1e40af;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.85rem;
        display: inline-block;
        margin: 0.2rem;
        font-weight: 500;
    }
    
    .skill-gap {
        background-color: #fee2e2;
        color: #dc2626;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.85rem;
        display: inline-block;
        margin: 0.2rem;
        font-weight: 500;
    }
    
    /* Tables */
    .dataframe {
        border: none !important;
    }
    
    .dataframe td, .dataframe th {
        border: none !important;
        padding: 12px !important;
    }
    
    .dataframe tr:hover {
        background-color: #f3f4f6;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if 'resumes' not in st.session_state:
    st.session_state.resumes = []
if 'job_description' not in st.session_state:
    st.session_state.job_description = ""
if 'results' not in st.session_state:
    st.session_state.results = None


def main():
    """Main application function"""
    
    # Sidebar
    with st.sidebar:
        st.title("📄 Resume Screening")
        st.markdown("---")
        
        page = st.radio(
            "Navigation",
            ["🏠 Home", "📝 Single Resume", "📊 Batch Screening", "📈 Analytics"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.markdown("### About")
        st.info(
            "AI-powered resume screening system that automatically "
            "ranks candidates based on job requirements."
        )
        
        st.markdown("### Features")
        st.markdown("""
        - Resume parsing (PDF/DOCX/TXT)
        - Skill extraction & matching
        - Candidate ranking
        - Skill gap analysis
        """)
    
    # Main content
    if page == "🏠 Home":
        show_home_page()
    elif page == "📝 Single Resume":
        show_single_resume_page()
    elif page == "📊 Batch Screening":
        show_batch_screening_page()
    elif page == "📈 Analytics":
        show_analytics_page()


def show_home_page():
    """Display home page"""
    st.title("🎯 Resume / Candidate Screening System")
    st.markdown("### Automate your hiring process with AI-powered resume analysis")
    
    # Feature highlights
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📄 Resume Parsing", "PDF/DOCX/TXT")
    with col2:
        st.metric("🎯 Skill Matching", "100+ Skills")
    with col3:
        st.metric("📊 Auto Ranking", "ML-Powered")
    with col4:
        st.metric("⚡ Speed", "<1 sec/resume")
    
    st.markdown("---")
    
    # How it works
    st.markdown("## How It Works")
    
    steps_col1, steps_col2, steps_col3 = st.columns(3)
    
    with steps_col1:
        st.markdown("""
        ### 1️⃣ Upload
        Upload resumes in PDF, DOCX, or TXT format.
        Add job description with requirements.
        """)
    
    with steps_col2:
        st.markdown("""
        ### 2️⃣ Analyze
        AI extracts skills, experience, and education.
        Matches against job requirements.
        """)
    
    with steps_col3:
        st.markdown("""
        ### 3️⃣ Rank
        Get ranked candidate list with scores.
        View skill gaps and recommendations.
        """)
    
    st.markdown("---")
    
    # Sample demonstration
    st.markdown("## Quick Start")
    
    demo_col1, demo_col2 = st.columns(2)
    
    with demo_col1:
        if st.button("📝 Screen Single Resume", use_container_width=True):
            st.session_state.page = "📝 Single Resume"
            st.rerun()
    
    with demo_col2:
        if st.button("📊 Batch Process Multiple Resumes", use_container_width=True):
            st.session_state.page = "📊 Batch Screening"
            st.rerun()


def show_single_resume_page():
    """Screen a single resume"""
    st.title("📝 Single Resume Screening")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Upload Resume")
        resume_file = st.file_uploader(
            "Choose a resume file",
            type=['txt', 'pdf', 'docx'],
            help="Upload resume in TXT, PDF, or DOCX format"
        )
    
    with col2:
        st.markdown("### Job Description")
        job_description = st.text_area(
            "Enter job requirements",
            height=200,
            placeholder="Paste job description here..."
        )
    
    if resume_file and job_description:
        if st.button("🔍 Analyze Resume", use_container_width=True):
            with st.spinner("Analyzing resume..."):
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(resume_file.name)[1]) as tmp_file:
                    tmp_file.write(resume_file.getvalue())
                    tmp_path = tmp_file.name
                
                try:
                    # Parse resume
                    parser = ResumeParser()
                    resume_data = parser.parse_resume(tmp_path)
                    
                    # Extract skills
                    extractor = SkillExtractor()
                    skills = extractor.extract_skills(resume_data['cleaned_text'])
                    
                    # Match with job
                    matcher = JobMatcher()
                    job_data = matcher.parse_job_description(job_description)
                    
                    # Add skills to resume data
                    resume_data.update(skills)
                    resume_data['name'] = resume_data.get('name') or resume_file.name
                    
                    # Calculate match score
                    score_data = matcher.calculate_match_score(resume_data, job_data)
                    
                    # Display results
                    display_single_resume_results(resume_data, score_data, job_data)
                    
                finally:
                    # Clean up temp file
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)


def display_single_resume_results(resume_data: Dict, score_data: Dict, job_data: Dict):
    """Display results for single resume analysis"""
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")
    
    # Overall score
    score = score_data['overall_score']
    if score >= 80:
        score_class = "score-excellent"
        recommendation = "STRONGLY RECOMMENDED"
    elif score >= 65:
        score_class = "score-good"
        recommendation = "RECOMMENDED"
    elif score >= 50:
        score_class = "score-moderate"
        recommendation = "CONSIDER"
    else:
        score_class = "score-poor"
        recommendation = "NOT RECOMMENDED"
    
    st.markdown(f"""
    <div style='text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 15px; color: white;'>
        <h1 style='color: white; margin: 0;'>{score}%</h1>
        <h3 style='color: white; margin: 0.5rem 0;'>Match Score</h3>
        <div class='{score_class}'>{recommendation}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("###")
    
    # Score breakdown
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🎯 Skills", f"{score_data['skill_score']}%")
    with col2:
        st.metric("⏱️ Experience", f"{score_data['experience_score']}%")
    with col3:
        st.metric("🎓 Education", f"{score_data['education_score']}%")
    with col4:
        st.metric("📄 Text Match", f"{score_data['text_similarity']}%")
    
    # Matched skills
    st.markdown("### ✅ Matched Skills")
    if score_data['matched_skills']:
        skills_html = " ".join([f"<span class='skill-tag'>{skill}</span>" for skill in score_data['matched_skills']])
        st.markdown(skills_html, unsafe_allow_html=True)
    else:
        st.info("No direct skill matches found")
    
    # Skill gap analysis
    st.markdown("### ⚠️ Skill Gap Analysis")
    analyzer = SkillGapAnalyzer()
    gap_analysis = analyzer.analyze_gap(
        resume_data.get('technical_skills', []),
        job_data.get('required_skills', [])
    )
    
    if gap_analysis['critical_gaps']:
        st.markdown("**Missing Required Skills:**")
        gaps_html = " ".join([f"<span class='skill-gap'>{skill}</span>" for skill in gap_analysis['critical_gaps']])
        st.markdown(gaps_html, unsafe_allow_html=True)
    
    # Recommendations
    st.markdown("### 💡 Recommendations")
    recommendations = analyzer.generate_recommendations(gap_analysis)
    for rec in recommendations:
        st.markdown(rec)


def show_batch_screening_page():
    """Batch process multiple resumes"""
    st.title("📊 Batch Resume Screening")
    
    # File upload
    st.markdown("### Upload Resumes")
    uploaded_files = st.file_uploader(
        "Choose resume files",
        type=['txt', 'pdf', 'docx'],
        accept_multiple_files=True,
        help="Upload multiple resumes for batch processing"
    )
    
    # Job description
    st.markdown("### Job Description")
    job_description = st.text_area(
        "Enter job requirements",
        height=150,
        placeholder="Paste job description with required skills..."
    )
    
    if uploaded_files and job_description:
        st.info(f"📁 {len(uploaded_files)} resumes uploaded")
        
        if st.button("🚀 Process All Resumes", use_container_width=True):
            with st.spinner(f"Processing {len(uploaded_files)} resumes..."):
                results = process_batch_resumes(uploaded_files, job_description)
                st.session_state.results = results
                
                display_batch_results(results)


def process_batch_resumes(files, job_description: str) -> List[Dict]:
    """Process multiple resumes"""
    parser = ResumeParser()
    extractor = SkillExtractor()
    matcher = JobMatcher()
    
    # Parse job description
    job_data = matcher.parse_job_description(job_description)
    
    results = []
    
    for file in files:
        try:
            # Save temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.name)[1]) as tmp_file:
                tmp_file.write(file.getvalue())
                tmp_path = tmp_file.name
            
            # Parse resume
            resume_data = parser.parse_resume(tmp_path)
            
            # Extract skills
            skills = extractor.extract_skills(resume_data['cleaned_text'])
            resume_data.update(skills)
            resume_data['name'] = resume_data.get('name') or file.name
            
            # Calculate score
            score_data = matcher.calculate_match_score(resume_data, job_data)
            resume_data.update(score_data)
            
            results.append(resume_data)
            
            # Cleanup
            os.unlink(tmp_path)
            
        except Exception as e:
            st.error(f"Error processing {file.name}: {str(e)}")
    
    # Rank candidates
    ranking_model = RankingModel()
    ranked = ranking_model.rank_candidates(results)
    
    return ranked


def display_batch_results(ranked_candidates: List[CandidateScore]):
    """Display batch processing results"""
    st.markdown("---")
    st.markdown("## 🏆 Ranked Candidates")
    
    # Statistics
    stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
    
    model = RankingModel()
    stats = model.get_statistics(ranked_candidates)
    
    with stats_col1:
        st.metric("Total Candidates", stats['total_candidates'])
    with stats_col2:
        st.metric("Mean Score", f"{stats['mean_score']}%")
    with stats_col3:
        st.metric("Top Score", f"{stats['max_score']}%")
    with stats_col4:
        st.metric("Strongly Recommended", stats['strongly_recommended'])
    
    # Rankings table
    st.markdown("### 📋 Full Rankings")
    
    df_data = []
    for candidate in ranked_candidates:
        df_data.append({
            'Rank': f"#{candidate.rank}",
            'Name': candidate.name,
            'Overall Score': f"{candidate.overall_score}%",
            'Skills': f"{candidate.skill_score}%",
            'Experience': f"{candidate.experience_score}%",
            'Recommendation': candidate.recommendation,
            'Percentile': f"{candidate.percentile}th"
        })
    
    df = pd.DataFrame(df_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Download results
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Results (CSV)",
        data=csv,
        file_name="candidate_rankings.csv",
        mime="text/csv",
        use_container_width=True
    )


def show_analytics_page():
    """Display analytics dashboard"""
    st.title("📈 Analytics Dashboard")
    
    if st.session_state.results:
        results = st.session_state.results
        
        # Score distribution
        st.markdown("### Score Distribution")
        scores = [c.overall_score for c in results]
        
        fig = px.histogram(
            x=scores,
            nbins=20,
            labels={'x': 'Overall Score', 'y': 'Number of Candidates'},
            title='Candidate Score Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Top candidates
        st.markdown("### 🏆 Top 5 Candidates")
        model = RankingModel()
        top_5 = model.get_top_candidates(results, 5)
        
        for i, candidate in enumerate(top_5, 1):
            with st.expander(f"#{i} - {candidate.name} ({candidate.overall_score}%)"):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Overall Score", f"{candidate.overall_score}%")
                    st.metric("Skill Score", f"{candidate.skill_score}%")
                with col2:
                    st.metric("Experience Score", f"{candidate.experience_score}%")
                    st.metric("Recommendation", candidate.recommendation)
        
    else:
        st.info("👆 Process resumes in Batch Screening to see analytics")


if __name__ == "__main__":
    main()
