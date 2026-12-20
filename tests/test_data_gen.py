"""Prove that two consecutive runs with seed=42 are byte-identical."""

from src.matcher.data_gen import generate_dataset


def test_seed_42_reproducibility(tmp_path):
    dir_a = tmp_path / "run_a"
    dir_b = tmp_path / "run_b"

    paths_a = generate_dataset(output_dir=dir_a, seed=42)
    paths_b = generate_dataset(output_dir=dir_b, seed=42)

    for key in ("candidates", "jobs", "applications"):
        bytes_a = open(paths_a[key], "rb").read()
        bytes_b = open(paths_b[key], "rb").read()
        assert bytes_a == bytes_b, f"{key}.jsonl differs between two seeded runs!"


def test_dataset_sizes(tmp_path):
    import json

    paths = generate_dataset(output_dir=tmp_path, seed=42)

    def count_lines(p):
        return sum(1 for _ in open(p, encoding="utf-8"))

    assert count_lines(paths["candidates"]) == 300
    assert count_lines(paths["jobs"]) == 60
    assert count_lines(paths["applications"]) == 1200

    # Every outcome references a valid candidate and job
    cand_ids = {json.loads(l)["candidate_id"] for l in open(paths["candidates"], encoding="utf-8")}
    job_ids = {json.loads(l)["job_id"] for l in open(paths["jobs"], encoding="utf-8")}
    for line in open(paths["applications"], encoding="utf-8"):
        rec = json.loads(line)
        assert rec["candidate_id"] in cand_ids
        assert rec["job_id"] in job_ids
        assert rec["shortlisted"] in (0, 1)