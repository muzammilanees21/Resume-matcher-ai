"""Deterministic synthetic data generator for resume-matcher-ai.

Running this module twice with the same seed produces byte-identical
JSONL output files. No external APIs or paid keys are required.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42

# Fixed window: 6 months of timestamps (2026-01-01 -> 2026-06-30)
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 6, 30, 23, 59, 59)

# Skill pool with realistic messiness: mixed casing, trailing spaces,
# and aliases for the same underlying skill (Week 2 will normalize these).
SKILL_VARIANTS = [
    ["Python", "python", "python ", "PYTHON"],
    ["SQL", "sql", "Sql"],
    ["Machine Learning", "machine learning", "ML"],
    ["Java", "java", "JAVA"],
    ["JavaScript", "javascript", "JS"],
    ["Node.js", "NodeJS", "nodejs", "node js"],
    ["React", "react", "ReactJS", "react.js"],
    ["Docker", "docker", "DOCKER"],
    ["AWS", "aws", "Amazon Web Services"],
    ["Excel", "excel", "MS Excel"],
    ["Communication", "communication", "COMMUNICATION"],
    ["Pandas", "pandas", "PANDAS"],
    ["FastAPI", "fastapi", "Fast Api"],
    ["Kubernetes", "kubernetes", "k8s"],
]

CANONICAL_SKILLS = [variants[0] for variants in SKILL_VARIANTS]

CITIES = ["Karachi", "Lahore", "Islamabad", "Faisalabad", "Rawalpindi",
          "Multan", "Peshawar", "Quetta", "Hyderabad", "Sialkot"]

JOB_TITLES = [
    "Junior Python Developer", "Data Analyst", "ML Engineer Intern",
    "Full Stack Developer", "Backend Developer (Node.js)",
    "DevOps Engineer", "Data Scientist", "React Developer",
    "Business Analyst", "QA Engineer", "Cloud Support Engineer",
    "Python/Django Developer",
]

FIRST_NAMES = ["Ali", "Fatima", "Ahmed", "Ayesha", "Bilal", "Zainab",
               "Usman", "Maryam", "Hassan", "Hira", "Tariq", "Sana"]
LAST_NAMES = ["Khan", "Ahmed", "Raza", "Hussain", "Malik", "Sheikh",
              "Butt", "Chaudhry", "Ali", "Iqbal"]

N_CANDIDATES = 300
N_JOBS = 60
N_OUTCOMES = 1200


def _random_timestamp(rng):
    """Return a deterministic ISO timestamp inside the 6-month window."""
    delta_seconds = int((END_DATE - START_DATE).total_seconds())
    offset = rng.randint(0, delta_seconds)
    return (START_DATE + timedelta(seconds=offset)).isoformat()


def _messy_skills(rng, skills, max_skills):
    """Pick skills and return them with messy/alias variants applied."""
    chosen = rng.sample(skills, k=rng.randint(1, max_skills))
    messy = []
    for skill in chosen:
        variants = next(v for v in SKILL_VARIANTS if v[0] == skill)
        messy.append(rng.choice(variants))
    return messy


def generate_candidates(rng):
    candidates = []
    for i in range(1, N_CANDIDATES + 1):
        # ~20% fresh grads with sparse profiles
        is_fresh_grad = rng.random() < 0.20
        years_exp = 0 if is_fresh_grad else rng.randint(1, 12)
        max_skills = 3 if is_fresh_grad else 8

        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        raw_skills = _messy_skills(rng, CANONICAL_SKILLS, max_skills)

        resume_text = (
            f"{first} {last} is a {'junior ' if is_fresh_grad else ''}professional "
            f"based in {rng.choice(CITIES)} with {years_exp} year(s) of experience. "
            f"Skills: {', '.join(raw_skills)}. "
            f"{'Recent graduate seeking first opportunity.' if is_fresh_grad else 'Experienced in delivering production work.'}"
        )

        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })
    return candidates


def generate_jobs(rng):
    jobs = []
    for i in range(1, N_JOBS + 1):
        title = rng.choice(JOB_TITLES)
        jobs.append({
            "job_id": f"J{i:04d}",
            "title": title,
            "required_skills": _messy_skills(rng, CANONICAL_SKILLS, 4),
            "preferred_skills": _messy_skills(rng, CANONICAL_SKILLS, 3),
            "created_at": _random_timestamp(rng),
        })
    return jobs


def generate_outcomes(rng, candidates, jobs):
    """Sample candidate-job pairs; shortlisting probability depends on
    skill overlap so the dataset has learnable signal."""
    outcomes = []
    seen_pairs = set()
    while len(outcomes) < N_OUTCOMES:
        cand = rng.choice(candidates)
        job = rng.choice(jobs)
        pair = (cand["candidate_id"], job["job_id"])
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)

        cand_skills = {s.strip().lower() for s in cand["raw_skills"]}
        overlap = sum(1 for s in job["required_skills"] if s.strip().lower() in cand_skills)
        # Messy aliases rarely match perfectly -> keep probability modest
        p_shortlist = min(0.10 + 0.18 * overlap, 0.85)
        shortlisted = 1 if rng.random() < p_shortlist else 0

        outcomes.append({
            "candidate_id": cand["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": _random_timestamp(rng),
            "shortlisted": shortlisted,
        })
    return outcomes


def _write_jsonl(path, records):
    """Write records deterministically (sorted keys + stable encoding)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")


def generate_dataset(output_dir="data/synthetic", seed=SEED):
    """Generate all three JSONL files. Returns a dict of output paths."""
    rng = random.Random(seed)  # local RNG, never touches global state

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    outcomes = generate_outcomes(rng, candidates, jobs)

    output_dir = Path(output_dir)
    _write_jsonl(output_dir / "candidates.jsonl", candidates)
    _write_jsonl(output_dir / "jobs.jsonl", jobs)
    _write_jsonl(output_dir / "applications.jsonl", outcomes)

    return {
        "candidates": str(output_dir / "candidates.jsonl"),
        "jobs": str(output_dir / "jobs.jsonl"),
        "applications": str(output_dir / "applications.jsonl"),
    }


if __name__ == "__main__":
    paths = generate_dataset()
    for name, p in paths.items():
        print(f"Wrote {name}: {p}")