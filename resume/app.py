import streamlit as st
import os
from pathlib import Path
import json
import base64
from extractor import extract_from_uploaded_file
from templatefiller import fill_dossier_template
from pdfgenerator import create_pdf
from docxgenerator import create_docx  
from jd_enhancer import enhance_resume_with_jd
from config import TEMP_DIR, OUTPUT_DIR

st.set_page_config(
    page_title="Resume to Dossier Converter",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    /* Main Background */
    .stApp {
        min-height: 100vh;
    }
    
    /* Main Container */
    .main-container {
        background: #cee2ed;
        border-radius: 20px;
        padding: 2.5rem;
        margin: 2rem auto;
        max-width: 1000px;
        box-shadow: 0 10px 40px #cee2ed;
        animation: fadeIn 1s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Header */
    .header-container {
        text-align: center;
        margin-bottom: 1rem;
    
    }
    
    /* ✅ GET AHEAD STAY AHEAD Styling */
    .brand-tagline {
        font-size: 3.5rem;
        font-weight: 900;
        color: #111;
        letter-spacing: 2px;
        margin-bottom: 1.5rem;
        text-transform: uppercase;
        line-height: 1.2;
    }
    
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        color: Black;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        font-size: 2.5 rem;
        color: Black;
        font-weight: 600;
        line-height: 2;
        letter-spacing: 2px;
    }
    
    /* Get Started Section */
    .get-started-section {
        background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        text-align: center;
        border: 2px solid #d1d5db;
    }
    
    /* Upload Section */
    .upload-section-container {
        
        border-radius: 15px;
        padding: 0;
        margin: 2rem 0;
        border: 2px solid blue;
        overflow: hidden;
    }
    
    .upload-header {
        background: linear-gradient(90deg,  rgb(36, 42, 216) ,rgb(36, 42, 216));
        padding: 1.5rem;
       
        text-align: center;
    }
    .upload-header h3 {
    color: white;
    margin: 0;
    font-weight: 700;
}

    
    .upload-card {
        background: #fafafa;
        padding: 3rem 2rem;
        border: 2px dashed #9ca3af;
        text-align: center;
        min-height: 200px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(45deg, rgb(36, 42, 216) ,rgb(36, 42, 216));
        color: white;
        font-weight: 600;
        padding: 0.75rem 2rem;
        border-radius: 10px;
        border: none;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px #cee2ed;
    }
    
    /* Custom Info Boxes */
    .stAlert {
        border-radius: 10px;
        animation: slideIn 0.5s ease-out;
    }
    
    @keyframes slideIn {
        from { 
            opacity: 0;
            transform: translateX(-20px);
        }
        to { 
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Error Message Styling */
    .error-container {
        animation: shake 0.5s ease-in-out;
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    /* Spinner Customization */
    .stSpinner > div {
        border-color: #7c3aed !important;
    }
    
    /* File Uploader Enhancement */
    [data-testid="stFileUploader"] {
        border-radius: 12px;
        border: 2px dashed #9ca3af;
        padding: 2rem;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #7c3aed;
        background: #faf5ff;
    }
    
    /* Success Message */
    .success-box {
        background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        border-left: 5px solid #22c55e;
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
        animation: slideIn 0.5s ease-out;
    }
    
    /* Metric Cards */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }
    
    [data-testid="metric-container"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 4px 15px rgba(124, 58, 237, 0.15);
    }
    
</style>
""", unsafe_allow_html=True)


# ============================================
# SESSION STATE INITIALIZATION
# ============================================
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None
if 'extracted_data' not in st.session_state:
    st.session_state.extracted_data = None
if 'formatted_dossier' not in st.session_state:
    st.session_state.formatted_dossier = None
if 'pdf_path' not in st.session_state:
    st.session_state.pdf_path = None
if 'docx_path' not in st.session_state:  
    st.session_state.docx_path = None
if 'pdf_generated' not in st.session_state:
    st.session_state.pdf_generated = False
if 'candidate_name' not in st.session_state:
    st.session_state.candidate_name = None
if 'processing_steps' not in st.session_state:
    st.session_state.processing_steps = [1, 0, 0]

# NEW: JD Enhancement State
if 'jd_and_instructions' not in st.session_state:
    st.session_state.jd_and_instructions = ""
if 'jd_enhancement_applied' not in st.session_state:
    st.session_state.jd_enhancement_applied = False


def reset_state():
    """Reset all session state variables"""
    st.session_state.uploaded_file = None
    st.session_state.extracted_data = None
    st.session_state.formatted_dossier = None
    st.session_state.pdf_path = None
    st.session_state.docx_path = None 
    st.session_state.pdf_generated = False
    st.session_state.candidate_name = None
    st.session_state.processing_steps = [1, 0, 0]
    # NEW: Reset JD state
    st.session_state.jd_and_instructions = ""
    st.session_state.jd_enhancement_applied = False


def process_resume(uploaded_file):
    """Process the uploaded resume through the complete pipeline"""
    try:
        st.session_state.processing_steps = [1, 0, 0]
        st.info("🔄 Step 1/4: Extracting data from resume...")
        extracted_data = extract_from_uploaded_file(uploaded_file, TEMP_DIR)
        
        st.session_state.extracted_data = extracted_data
        st.session_state.candidate_name = extracted_data.get('name', 'Unknown')
        st.session_state.processing_steps = [1, 1, 0, 0]
        st.success("✅ Data extracted successfully!")
        
        # ✨✨✨ NEW: JD ENHANCEMENT STEP ✨✨✨
        if st.session_state.jd_enhancement_applied and st.session_state.jd_and_instructions:
            st.info("✨ Step 1.5/4: Enhancing resume with Job Description...")
            try:
                enhanced_data = enhance_resume_with_jd(
                    extracted_data,
                    st.session_state.jd_and_instructions
                )
                st.session_state.extracted_data = enhanced_data
                st.success("✅ Resume enhanced with JD-based improvements!")
            except Exception as e:
                st.warning(f"⚠️ JD enhancement failed: {str(e)}. Continuing with original data.")
        # ✨✨✨ END OF JD ENHANCEMENT ✨✨✨
        
        st.info("🔄 Step 2/4: Formatting into dossier template...")
        formatted_dossier = fill_dossier_template(st.session_state.extracted_data)
        st.session_state.formatted_dossier = formatted_dossier
        st.session_state.processing_steps = [1, 1, 1, 0]
        st.success("✅ Dossier formatted successfully!")
        
        st.info("🔄 Step 3/4: Generating PDF...")
        pdf_path = create_pdf(formatted_dossier, candidate_name=st.session_state.candidate_name)
        st.session_state.pdf_path = pdf_path
        st.success("✅ PDF generated successfully!")
        
        st.info("🔄 Step 4/4: Generating DOCX...")
        docx_path = create_docx(formatted_dossier, candidate_name=st.session_state.candidate_name)
        st.session_state.docx_path = docx_path
        st.session_state.pdf_generated = True
        st.success("✅ DOCX generated successfully!")
        
        return True, None
        
    except ValueError as ve:
        error_msg = str(ve)
        st.session_state.pdf_generated = False
        return False, error_msg
        
    except Exception as e:
        error_msg = str(e)
        st.session_state.pdf_generated = False
        
        if "Extraction failed" in error_msg or "API" in error_msg:
            error_msg = "⚠️ We encountered an issue processing your resume. Please ensure it's a valid resume file and try again."
        
        return False, error_msg


def main():
    """Main application function"""

    # ✅ Add logos in header (left and right corners)
    col1, col2, col3 = st.columns([1, 3, 1])

    with col1:
        if Path("TH_LOGO.png").exists():
            st.image("TH_LOGO.png", width=150)

    with col3:
        if Path("TH_Great.png").exists():
            st.image("TH_Great.png", width=100)

    # ✅ Header with "GET AHEAD. STAY AHEAD"
    st.markdown("""
    <div class="header-container">
        <div class="main-header">GET AHEAD STAY AHEAD</div>
        <div class="sub-header">
            RESUME TO DOSSIER CONVERTER.
        </div>
    </div>
""", unsafe_allow_html=True)

    
    # Upload Section
    st.markdown("""
        <div class="upload-section-container">
            <div class="upload-header">
                <h3>📤 Upload Resume</h3>
            </div>
    """, unsafe_allow_html=True)
    
    # File uploader
    uploaded_file = st.file_uploader(
        " ",
        type=['pdf', 'docx'],
        help="Supported formats: PDF, DOCX",
        key="file_uploader",
        label_visibility="collapsed"
    )
    
    st.markdown('</div></div>', unsafe_allow_html=True)
    
    # Display uploaded file info
    if uploaded_file is not None:
        st.session_state.uploaded_file = uploaded_file
        
        # File information cards
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"**📄 File Name**\n\n{uploaded_file.name}")
        with col2:
            file_size = uploaded_file.size / 1024
            st.info(f"**📊 File Size**\n\n{file_size:.2f} KB")
        with col3:
            file_type = uploaded_file.name.split('.')[-1].upper()
            st.info(f"**📝 File Type**\n\n{file_type}")
        
        # Clear button
        if st.button("🗑️ Clear & Upload New", key="clear_button"):
            reset_state()
            st.rerun()
        
        st.markdown("---")
        
        # ✨✨✨ NEW: JD ENHANCEMENT SECTION ✨✨✨
        st.subheader("✨ Enhance with Job Description (Optional)")
        
        with st.expander("📋 Add Job Description + Instructions", expanded=False):
            st.markdown("""
            **How it works:**
            1. Paste the Job Description below
            2. Add your enhancement instructions (what to add where)
            3. AI will intelligently generate and ADD relevant content based on the JD
            
            **No need to write the actual content** - just tell AI where to add points from the JD!
            """)
            
            # Single text area for JD + Instructions
            jd_and_instructions = st.text_area(
                "Job Description + Enhancement Instructions",
                height=300,
                placeholder="""Paste your content here:

JOB DESCRIPTION:
[Paste the complete job description here...]

INSTRUCTIONS:
Below points to be mentioned in Summary

Below points to be mentioned in Technical Skills

Below points to be mentioned in Current Role responsibilities

(AI will automatically generate 2-3 relevant points for each section based on the JD above)""",
                help="Paste JD first, then add instructions. AI will read the JD and generate appropriate additions.",
                key="jd_input"
            )
            
            # Apply Enhancement Button
            apply_disabled = len(jd_and_instructions.strip()) < 100
            
            if st.button("✨ Apply JD Enhancement", key="apply_jd", disabled=apply_disabled):
                if len(jd_and_instructions.strip()) < 100:
                    st.error("⚠️ Please provide both Job Description and Instructions (minimum 100 characters).")
                else:
                    st.session_state.jd_and_instructions = jd_and_instructions
                    st.session_state.jd_enhancement_applied = True
                    st.success("✅ JD enhancement will be applied!")
                    st.info("👇 Now click 'Generate Professional Dossier' below to process the resume with JD enhancement!")
            
            # Show current enhancement status
            if st.session_state.jd_enhancement_applied:
                st.info(f"🎯 **Enhancement Active** - JD-based improvements will be added")
                if st.button("❌ Remove JD Enhancement", key="remove_jd"):
                    st.session_state.jd_and_instructions = ""
                    st.session_state.jd_enhancement_applied = False
                    st.success("✅ JD enhancement removed!")
                    st.rerun()
        
        # ✨✨✨ END OF JD ENHANCEMENT SECTION ✨✨✨
        
        st.markdown("---")

        # Process Section
        st.subheader("⚙️ Process Resume")

        process_button = st.button(
            "🚀 **Generate Professional Dossier**",
            key="process_button",
            disabled=st.session_state.pdf_generated,
            use_container_width=True
        )
        
        if process_button:
            with st.spinner("⏳ Processing resume... This may take a few moments."):
                success, error_message = process_resume(uploaded_file)
                if not success:
                    st.error(f"❌ Error: {error_message}")
        
        # Preview Section
        if st.session_state.formatted_dossier and st.session_state.pdf_generated:
            st.markdown("---")
            st.subheader("👁️ Preview Results")
            
            # Metrics
            if st.session_state.extracted_data:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    name = st.session_state.extracted_data.get('name', 'N/A')
                    st.metric("👤 Candidate", name if len(name) <= 15 else name[:15] + "...")
            
            # Tabs
            tab1, tab2 = st.tabs(["📝 Formatted Dossier", "📊 Extracted Data"])
            with tab1:
                st.markdown(st.session_state.formatted_dossier)
            with tab2:
                if st.session_state.extracted_data:
                    st.json(st.session_state.extracted_data)
            
            st.markdown("---")
            st.subheader("📥 Download Resume")
            
            # TWO DOWNLOAD BUTTONS - Side by Side
            col1, col2 = st.columns(2)
            
            # PDF Download Button
            with col1:
                try:
                    with open(st.session_state.pdf_path, 'rb') as pdf_file:
                        pdf_bytes = pdf_file.read()
                    
                    st.download_button(
                        label="📄 Download as PDF",
                        data=pdf_bytes,
                        file_name=f"Resume_{st.session_state.candidate_name.replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"❌ Error reading PDF file: {str(e)}")
            
            # DOCX Download Button
            with col2:
                try:
                    with open(st.session_state.docx_path, 'rb') as docx_file:
                        docx_bytes = docx_file.read()
                    
                    st.download_button(
                        label="📝 Download as DOCX",
                        data=docx_bytes,
                        file_name=f"Resume_{st.session_state.candidate_name.replace(' ', '_')}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"❌ Error reading DOCX file: {str(e)}")
    
    else:
        # When no file is uploaded
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
                <div style="background: white; padding: 1.5rem; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
                    <h4>✨ Key Features</h4>
                    <ul>
                        <li>AI-powered data extraction</li>
                        <li>Professional formatting</li>
                        <li>JD-based resume enhancement</li>
                        <li>PDF & DOCX generation</li>
                        <li>Smart resume validation</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
                <div style="background: white; padding: 1.5rem; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
                    <h4>✅ Supported Formats</h4>
                    <div style="display: flex; gap: 10px; margin-top: 1rem;">
                        <span style="padding: 0.5rem 1rem; background: linear-gradient(45deg, rgb(36, 42, 216), rgb(36, 42, 216)); color: white; border-radius: 10px; font-weight: 600;">PDF</span>
                        <span style="padding: 0.5rem 1rem; background: linear-gradient(45deg, rgb(36, 42, 216), rgb(36, 42, 216)); color: white; border-radius: 10px; font-weight: 600;">DOCX</span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        
        with st.expander("📚 How to Use This Tool"):
            st.markdown("""
            1. **📤 Upload** - Drag & drop your resume file
            2. **✨ Enhance (Optional)** - Add Job Description + tell AI where to add points
            3. **⚙️ Process** - Click "Generate Professional Dossier"
            4. **📥 Download** - Choose PDF or DOCX format
            """)
    
    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()