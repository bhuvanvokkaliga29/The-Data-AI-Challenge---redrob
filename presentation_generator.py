from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Intelligent Candidate Discovery & Ranking', 0, 1, 'C')
        self.ln(10)

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 6, body)
        self.ln(10)

pdf = PDF()
pdf.add_page()

# Intro
pdf.chapter_title('1. The Approach: Heuristic Feature Extraction')
body1 = (
    "Our approach eschews heavy inference-time LLM calls to easily beat the <5 minute "
    "CPU constraints required by the challenge sandbox rules. "
    "Instead of processing raw JSON profiles with expensive transformers at runtime, we "
    "implemented a highly optimized heuristic scoring mechanism."
)
pdf.chapter_body(body1)

# JD Alignment
pdf.chapter_title('2. Job Description Alignment')
body2 = (
    "The Senior AI Engineer JD asks for specific criteria: 5-9 years of experience, "
    "production scale vector databases (Pinecone, Qdrant, etc.), retrieval systems, "
    "and evaluation metrics (NDCG, MRR, MAP).\n\n"
    "Our script scans candidate text features for explicit JD keyword occurrences, applying "
    "weights based on the importance of the term. We reward candidates based in preferred "
    "locations like Pune or Noida."
)
pdf.chapter_body(body2)

# Disqualifiers
pdf.chapter_title('3. Penalty & Disqualifier Engines')
body3 = (
    "The JD listed strict disqualifiers which our script targets directly:\n"
    "- Purely consulting background (TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini) without product roles.\n"
    "- Title chasing: job hopping (less than 1.5 year average tenure across >= 4 companies).\n"
    "- Pure researchers: Candidates with 'research' titles but no 'engineer' titles.\n\n"
    "We heavily penalize these traits, dropping their final score drastically."
)
pdf.chapter_body(body3)

# Behavioral and Honeypots
pdf.chapter_title('4. Behavioral Signals and Honeypot Detection')
body4 = (
    "We use the redrob_signals object to enhance scoring:\n"
    "- Positive multipliers are applied for high Recruiter Response Rate.\n"
    "- Penalty multipliers are applied for long notice periods.\n\n"
    "Crucially, our system protects against artificial honeypot traps. For example, if a "
    "candidate claims 6 years of total experience, but lists a single role with a duration of "
    "8 years, our logic detects this impossible state and instantly sets their score to -1."
)
pdf.chapter_body(body4)

# Deterministic Reasoning
pdf.chapter_title('5. Reasoning Generation')
body5 = (
    "For the reasoning column, we deterministically assemble clear, factual sentences based on "
    "the features the script found. This guarantees zero hallucination. If a candidate was "
    "selected because they matched 'pinecone' and 'sentence-transformers', the reasoning "
    "will state exactly that, providing trustworthy insights for the recruiters."
)
pdf.chapter_body(body5)

pdf.output(r'c:\Users\HP\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\redrob_candidate_ranker\presentation.pdf', 'F')
print("Successfully generated presentation.pdf")
