# Resume Matcher AI

AI-powered resume–job matching with a deterministic synthetic dataset.
Zero paid API keys required.

## Setup (3 steps)

```bash
# 1. Clone the repo
git clone https://github.com/&lt;your-username&gt;/resume-matcher-ai.git
cd resume-matcher-ai

# 2. Create a virtual environment and install pinned dependencies
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Run tests (includes byte-identical reproducibility check)
pytest -v
