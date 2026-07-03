# 🩺 SOAP Scribe

AI-powered clinical documentation assistant that converts doctor-patient conversation transcripts into structured SOAP notes and referral letters.

## What it does

Paste a doctor-patient conversation transcript and SOAP Scribe generates:

- **SOAP Notes** — Structured Subjective, Objective, Assessment, and Plan documentation
- **Referral Letters** — Professional specialist referral letters with relevant clinical details

## Why I built this

As a Research Assistant in the Software Quality Lab at the University of Saskatchewan, I work with NLP pipelines and text classification daily. I wanted to explore how those same NLP skills apply to a real clinical workflow problem — reducing the documentation burden that contributes to clinician burnout.

This prototype uses synthetic transcripts only. No real patient data is processed or stored.

## Tech Stack

- **Python** + **Streamlit** — Frontend and app framework
- **Anthropic Claude API** — NLP processing and structured text generation
- **Prompt Engineering** — Custom clinical documentation prompts for SOAP and referral formats

## Try it

1. Clone the repo:
```bash
git clone https://github.com/Chubi1407/soap-scribe.git
cd soap-scribe
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the app:
```bash
streamlit run app.py
```

4. Enter your Anthropic API key in the sidebar and paste a transcript (or use the sample).

## Live Demo

[soap-scribe.streamlit.app](https://soap-scribe.streamlit.app)

## Author

**Chibuikem Emeka-Nwuba**  
CS @ University of Saskatchewan (2026)  
[Portfolio](https://chibuikem.vercel.app) | [LinkedIn](https://linkedin.com/in/chibuikemnwuba) | [GitHub](https://github.com/Chubi1407)
