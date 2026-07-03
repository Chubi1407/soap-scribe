import streamlit as st
import anthropic
import json

st.set_page_config(
    page_title="SOAP Scribe",
    page_icon="🩺",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #0f766e;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6b7280;
        margin-top: 0;
        margin-bottom: 2rem;
    }
    .soap-section {
        background-color: #f0fdfa;
        border-left: 4px solid #0f766e;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        border-radius: 0 8px 8px 0;
    }
    .soap-label {
        font-weight: 700;
        color: #0f766e;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
    }
    .referral-section {
        background-color: #eff6ff;
        border-left: 4px solid #1d4ed8;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        border-radius: 0 8px 8px 0;
    }
    .referral-label {
        font-weight: 700;
        color: #1d4ed8;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
    }
    .meta-info {
        background-color: #f9fafb;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #374151;
    }
    .disclaimer {
        font-size: 0.75rem;
        color: #9ca3af;
        margin-top: 2rem;
        padding: 0.75rem;
        border-top: 1px solid #e5e7eb;
    }
</style>
""", unsafe_allow_html=True)

# --- Sample transcripts ---
SAMPLE_SOAP = """Doctor: Good morning, what brings you in today?

Patient: Hi doctor. I've been having this sharp pain in my right shoulder for about two weeks now. It started after I fell off my bike.

Doctor: I'm sorry to hear that. Can you describe the pain? Is it constant or does it come and go?

Patient: It's mostly constant, but it gets worse when I try to lift my arm above my head. I'd say it's about a 7 out of 10 on the pain scale.

Doctor: Have you taken anything for it?

Patient: Just ibuprofen, 400mg twice a day. It helps a little but doesn't fully take the pain away.

Doctor: Any numbness or tingling in your arm or fingers?

Patient: No, nothing like that. Just the pain.

Doctor: Alright, let me examine your shoulder. Can you raise your arm for me? I see you're having difficulty at about 90 degrees. There's some tenderness over the mid-clavicle area. I'd like to get an X-ray to rule out a fracture.

Patient: Do you think it could be broken?

Doctor: It's possible given the mechanism of injury. The X-ray will tell us. In the meantime, I'm going to prescribe naproxen 500mg twice daily, and I want you to use a sling to immobilize the shoulder. We'll follow up once we have the imaging results.

Patient: Okay, sounds good. Thank you, doctor.

Doctor: You're welcome. We'll call you as soon as the results are in. Take care."""

SAMPLE_REFERRAL = """Doctor: Good afternoon. I've reviewed your recent blood work and I'd like to discuss the results with you.

Patient: Sure, is everything okay?

Doctor: Your fasting glucose came back at 142 mg/dL, which is above the normal range. Your HbA1c is 7.2 percent. Combined with your symptoms of increased thirst, frequent urination, and the 10 pounds you've lost over the past three months without trying, I believe we're looking at Type 2 diabetes.

Patient: Oh no. My mother had diabetes too. What do we do now?

Doctor: I'd like to refer you to an endocrinologist, Dr. Sarah Chen, who specializes in diabetes management. She can help create a comprehensive treatment plan including medication, diet, and monitoring.

Patient: Will I need insulin?

Doctor: That's something Dr. Chen will determine based on a full evaluation. For now, I'm going to start you on metformin 500mg once daily with dinner, and I want you to begin monitoring your blood sugar at home. I'll also refer you to our diabetes education program.

Patient: Okay. Is there anything I should change right away?

Doctor: Yes, try to reduce your sugar and refined carbohydrate intake, and aim for 30 minutes of walking daily. We'll schedule a follow-up in four weeks to see how you're responding to the metformin.

Patient: Thank you, doctor. I appreciate you explaining everything."""


def get_soap_prompt(transcript):
    return f"""You are a clinical documentation assistant. Given the following doctor-patient conversation transcript, generate a structured SOAP note.

Use this exact format:

PATIENT INFORMATION:
- Patient Name: [Use "Patient" if not stated]
- Date of Service: [Today's date or "Not specified"]
- Provider: [Use doctor's name if stated, otherwise "Provider"]

SUBJECTIVE:
Document the patient's chief complaint, history of present illness, symptoms described, duration, severity, and any relevant history mentioned by the patient. Write in clinical language.

OBJECTIVE:
Document any physical examination findings, vital signs, observations, or test results mentioned by the doctor. Write in clinical language.

ASSESSMENT:
Provide the clinical assessment or differential diagnosis based on the subjective and objective findings.

PLAN:
Document the treatment plan including medications prescribed (with dosages), follow-up instructions, referrals, tests ordered, and patient education provided.

Here is the transcript:

{transcript}

Generate the SOAP note now. Be thorough but concise. Use clinical terminology where appropriate."""


def get_referral_prompt(transcript):
    return f"""You are a clinical documentation assistant. Given the following doctor-patient conversation transcript, generate a referral letter from the referring physician to the specialist.

Use this exact format:

REFERRAL LETTER

From: [Referring doctor's name or "Dr. [Last Name]"]
To: [Specialist name if mentioned, otherwise "Specialist"]
Date: [Today's date or "Not specified"]
Re: [Patient name or "Patient"] - [Brief reason for referral]

Dear [Specialist name or "Colleague"],

[Write a professional referral letter that includes:
- Reason for referral
- Relevant patient history and symptoms
- Examination findings
- Current medications
- Test results if mentioned
- Specific questions or requests for the specialist
- Any urgency indicators]

Thank you for seeing this patient. Please do not hesitate to contact me if you require any additional information.

Sincerely,
[Referring doctor's name]

Here is the transcript:

{transcript}

Generate the referral letter now. Keep it professional, concise, and clinically relevant."""


def format_soap_output(text):
    sections = {
        "PATIENT INFORMATION": "soap-section",
        "SUBJECTIVE": "soap-section",
        "OBJECTIVE": "soap-section",
        "ASSESSMENT": "soap-section",
        "PLAN": "soap-section"
    }
    
    html = ""
    current_section = None
    current_content = []
    
    for line in text.split("\n"):
        stripped = line.strip()
        found_section = False
        for section_name in sections:
            if stripped.upper().startswith(section_name):
                if current_section:
                    content = "<br>".join(current_content)
                    html += f'<div class="soap-section"><div class="soap-label">{current_section}</div>{content}</div>'
                current_section = section_name
                remainder = stripped[len(section_name):].lstrip(":").strip()
                current_content = [remainder] if remainder else []
                found_section = True
                break
        if not found_section and current_section:
            current_content.append(stripped)
    
    if current_section:
        content = "<br>".join(current_content)
        html += f'<div class="soap-section"><div class="soap-label">{current_section}</div>{content}</div>'
    
    return html if html else text


def format_referral_output(text):
    html = f'<div class="referral-section"><div class="referral-label">Referral Letter</div>{text.replace(chr(10), "<br>")}</div>'
    return html


# --- App Layout ---
st.markdown('<p class="main-header">🩺 SOAP Scribe</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-powered clinical documentation from doctor-patient conversations. Paste a transcript and get a structured SOAP note or referral letter in seconds.</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### Settings")
    api_key = st.text_input("Anthropic API Key", type="password", help="Get yours at console.anthropic.com")
    
    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    **SOAP Scribe** demonstrates how NLP can reduce clinical documentation burden.
    
    Built by [Chibuikem Emeka-Nwuba](https://chibuikem.vercel.app) as an exploration of AI-assisted clinical workflows.
    
    **Tech Stack:**
    - Python + Streamlit
    - Anthropic Claude API
    - NLP prompt engineering
    
    **Note:** This is a prototype using synthetic data. Not for clinical use.
    """)
    
    st.markdown("---")
    st.markdown("[GitHub](https://github.com/Chubi1407/soap-scribe) | [Portfolio](https://chibuikem.vercel.app)")

# Main content
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### Input")
    
    doc_type = st.radio(
        "Document type",
        ["SOAP Note", "Referral Letter"],
        horizontal=True
    )
    
    # Sample button
    if doc_type == "SOAP Note":
        if st.button("📋 Load sample transcript", use_container_width=True):
            st.session_state.transcript = SAMPLE_SOAP
    else:
        if st.button("📋 Load sample transcript", use_container_width=True):
            st.session_state.transcript = SAMPLE_REFERRAL
    
    transcript = st.text_area(
        "Paste doctor-patient conversation",
        value=st.session_state.get("transcript", ""),
        height=400,
        placeholder="Doctor: What brings you in today?\n\nPatient: I've been having headaches for the past week..."
    )
    
    generate = st.button("Generate Documentation", type="primary", use_container_width=True)

with col2:
    st.markdown("### Output")
    
    if generate:
        if not api_key:
            st.error("Please enter your Anthropic API key in the sidebar.")
        elif not transcript.strip():
            st.error("Please paste a conversation transcript.")
        else:
            with st.spinner("Generating clinical documentation..."):
                try:
                    client = anthropic.Anthropic(api_key=api_key)
                    
                    if doc_type == "SOAP Note":
                        prompt = get_soap_prompt(transcript)
                    else:
                        prompt = get_referral_prompt(transcript)
                    
                    message = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=2000,
                        messages=[
                            {"role": "user", "content": prompt}
                        ]
                    )
                    
                    result = message.content[0].text
                    
                    st.session_state.result = result
                    st.session_state.doc_type = doc_type
                    
                except anthropic.AuthenticationError:
                    st.error("Invalid API key. Please check your key and try again.")
                except Exception as e:
                    st.error(f"Something went wrong: {str(e)}")
    
    if "result" in st.session_state:
        if st.session_state.get("doc_type") == "SOAP Note":
            st.markdown(format_soap_output(st.session_state.result), unsafe_allow_html=True)
        else:
            st.markdown(format_referral_output(st.session_state.result), unsafe_allow_html=True)
        
        st.download_button(
            "📥 Download as text",
            st.session_state.result,
            file_name=f"{'soap_note' if st.session_state.get('doc_type') == 'SOAP Note' else 'referral_letter'}.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        st.markdown("""
        <div class="meta-info">
            Your generated documentation will appear here. Try loading a sample transcript to see it in action.
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div class="disclaimer">
    <strong>Disclaimer:</strong> This is a prototype demonstration built with synthetic data. It is not intended for clinical use. 
    No real patient data is processed, stored, or transmitted. All transcripts are processed in real-time and not retained.
    Built as a technical exploration of NLP-assisted clinical documentation workflows.
</div>
""", unsafe_allow_html=True)
