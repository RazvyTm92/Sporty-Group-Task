# Configuration Conflict Resolver

This tool detects configuration differences and conflicts between environments.

It supports multiple configuration sources and applies simple precedence rules to resolve them.

Currently supported sources:

- JSON configuration files
- Environment variables

Environment variables override values defined in the configuration file.

---

# Project Structure

resolver.py          Main application  
test_resolver.py     Basic unit test  
requirements.txt     Python dependencies  
Dockerfile           Container definition  
config.json          Example base configuration  
staging.json         Example staging environment  
production.json      Example production environment  
DECISIONS.md         Explanation of design decisions  

---

# Running Locally

Install dependencies:

pip install -r requirements.txt

Run the tool:

python resolver.py --config config.json

---

# Environment Variable Overrides

Environment variables can override configuration values.

Example:

APP_DB_HOST=prod-db
python resolver.py --config config.json

Expected output:

db.host: localhost -> prod-db

---

# Comparing Environments

The tool can detect conflicts between two configuration files.

Example:

python resolver.py --config staging.json --compare production.json

Example output:

Conflicts detected:

db.host
  A: staging-db
  B: prod-db

---

# Dry Run Mode

Dry run prints detected changes without applying them.

python resolver.py --config config.json --dry-run

---

# Running Tests

Install dependencies:

pip install -r requirements.txt

Run tests:

pytest

---

# Running with Docker

Build the container:

docker build -t config-resolver .

Run the tool:

docker run config-resolver python resolver.py --config config.json

Environment variable override example:

docker run -e APP_DB_HOST=prod-db config-resolver python resolver.py --config config.json

Compare environments:

docker run config-resolver python resolver.py --config staging.json --compare production.json

---

# Notes

The repository includes example configuration files (config.json, staging.json, production.json) so the tool can be tested immediately.
