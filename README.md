# Intelligent Candidate Discovery & Ranking
**Team:** Trust Builders

## Overview
This repository contains the candidate ranking solution for the Redrob Intelligent Candidate Discovery challenge.
It features a fast, rule-based heuristics engine designed to process 100k candidates under 5 minutes without needing a GPU or network access.

## Architecture
- **Keywords:** Weights extracted text features for specific JD mentions (e.g., `sentence-transformers`, `pinecone`, `ndcg`).
- **Disqualifiers:** Detects purely consulting backgrounds, title-chasers, and pure research backgrounds with no production engineering experience.
- **Behavioral Multipliers:** Analyzes `recruiter_response_rate`, location preferences, and notice periods.
- **Honeypot Trap Avoidance:** Analyzes dates to verify whether candidate work duration exceeds their total years of experience to filter out impossible synthetic candidates.

## Requirements
- Python 3.8+
- Standard libraries only. (No third party libraries to install)

## How to run
```bash
python rank.py --candidates ./candidates.jsonl --out ./team_trust_builders.csv
```

## Validate
```bash
python validate_submission.py team_trust_builders.csv
```
