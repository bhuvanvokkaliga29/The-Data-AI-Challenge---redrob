import json
import csv
import argparse
import sys

# Define target keywords from the JD
CORE_SKILLS = {
    'sentence-transformers': 2, 'openai embeddings': 2, 'bge': 1, 'e5': 1,
    'pinecone': 3, 'weaviate': 3, 'qdrant': 3, 'milvus': 3, 'opensearch': 2, 'elasticsearch': 2, 'faiss': 3,
    'python': 2,
    'ndcg': 2, 'mrr': 2, 'map': 2, 'a/b test': 2, 'offline-to-online': 2,
    'rag': 2, 'retrieval': 2, 'ranking': 2, 're-ranking': 2, 'hybrid search': 2,
    'llm': 1, 'lora': 1, 'qlora': 1, 'peft': 1, 'xgboost': 1
}

CONSULTING_FIRMS = {'tcs', 'infosys', 'wipro', 'accenture', 'cognizant', 'capgemini'}

def is_consulting(company_name):
    company_name = company_name.lower()
    for firm in CONSULTING_FIRMS:
        if firm in company_name:
            return True
    return False

def generate_reasoning(c, score, keywords_found, penalties, boosts):
    yoe = c.get('profile', {}).get('years_of_experience', 0)
    title = c.get('profile', {}).get('current_title', 'No Title')
    
    if score <= 0:
        return "Disqualified due to impossible profile metrics (Honeypot) or explicitly filtered background."
    
    reasoning = f"{title} with {yoe} years of experience. "
    
    if keywords_found:
        reasoning += f"Matches key JD concepts ({', '.join(list(keywords_found)[:3])}). "
    else:
        reasoning += "Lacks explicit JD keywords. "
        
    for b in boosts:
        reasoning += b + " "
        
    for p in penalties:
        reasoning += p + " "
        
    return reasoning.strip()

def process_candidate(c):
    profile = c.get('profile', {})
    career = c.get('career_history', [])
    skills = c.get('skills', [])
    signals = c.get('redrob_signals', {})
    
    yoe = profile.get('years_of_experience', 0)
    
    # Honeypot Check
    max_duration = max([r.get('duration_months', 0) for r in career], default=0)
    if max_duration > (yoe * 12 + 12) and yoe > 0:
        return -1, generate_reasoning(c, -1, [], [], [])
        
    max_skill_dur = max([s.get('duration_months', 0) for s in skills], default=0)
    if max_skill_dur > (yoe * 12 + 24) and yoe > 0:
        return -1, generate_reasoning(c, -1, [], [], [])
        
    penalties = []
    boosts = []
    
    # Consulting check
    if len(career) > 0 and all(is_consulting(r.get('company', '')) for r in career):
        penalties.append("Entirely consulting background.")
        
    # Research check
    has_eng = any('engineer' in r.get('title', '').lower() or 'developer' in r.get('title', '').lower() for r in career)
    has_research = any('research' in r.get('title', '').lower() for r in career)
    if has_research and not has_eng:
        penalties.append("Pure research background without engineering roles.")
        
    # Title chaser check (many companies, low tenure)
    if len(career) >= 4 and yoe > 0 and (yoe / len(career)) < 1.5:
        penalties.append("Frequent job hopping indicated.")

    # Location
    loc = profile.get('location', '').lower()
    if any(city in loc for city in ['pune', 'noida', 'mumbai', 'delhi', 'hyderabad']):
        boosts.append("Strong location match.")
        
    # Notice period
    np = signals.get('notice_period_days', 30)
    if np <= 30:
        boosts.append("Available to join quickly.")
    elif np > 60:
        penalties.append("Long notice period.")

    # Engagement
    rrr = signals.get('recruiter_response_rate', 0.5)
    if rrr < 0.2:
        penalties.append("Low responsiveness to recruiters.")

    # Keyword extraction
    text_corpus = (
        profile.get('headline', '') + " " + 
        profile.get('summary', '') + " " + 
        " ".join([r.get('description', '') for r in career]) + " " +
        " ".join([s.get('name', '') for s in skills])
    ).lower()
    
    score = 0.0
    keywords_found = set()
    for kw, weight in CORE_SKILLS.items():
        if kw in text_corpus:
            score += weight
            keywords_found.add(kw)
            
    # YOE scoring (ideal 4-9)
    if 4 <= yoe <= 9:
        score += 2
        boosts.append("Ideal experience level.")
    elif yoe > 9:
        score += 1

    # Penalty reductions
    score *= (0.7 ** len(penalties))
    
    # RRR multiplier
    score *= (0.5 + rrr)
    
    # Ensure honeypots are firmly 0
    if len(penalties) > 3 or score < 0:
        score = 0

    reasoning = generate_reasoning(c, score, keywords_found, penalties, boosts)
    
    return score, reasoning

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidates', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    candidates = []
    
    print(f"Reading candidates from {args.candidates}...")
    with open(args.candidates, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if not line.strip(): continue
            c = json.loads(line)
            cid = c.get('candidate_id')
            score, reasoning = process_candidate(c)
            candidates.append({'candidate_id': cid, 'score': score, 'reasoning': reasoning})
            
            if (i+1) % 10000 == 0:
                print(f"Processed {i+1} candidates...")

    print("Sorting and generating ranks...")
    # Sort by score descending, then candidate_id ascending for tie break
    candidates.sort(key=lambda x: (-x['score'], x['candidate_id']))
    
    # Take top 100
    top_100 = candidates[:100]
    
    print(f"Writing output to {args.out}...")
    with open(args.out, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['candidate_id', 'rank', 'score', 'reasoning'])
        for i, c in enumerate(top_100):
            writer.writerow([
                c['candidate_id'],
                i + 1,
                round(c['score'], 4),
                c['reasoning']
            ])
            
    print("Done!")

if __name__ == '__main__':
    main()
