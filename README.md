# TestRail Test Case Extractor

A simple Python CLI tool to extract test case details from TestRail.

## Features

- Interactive keyboard navigation for project and section selection
- Extract all test cases from a project or specific sections
- Export to both JSON and CSV formats
- Configurable output paths
- Automatic pagination for large test case sets

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

### Set Up Credentials

Create a `.env` file with your TestRail credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```
TESTRAIL_URL=https://yourcompany.testrail.io
TESTRAIL_USER=your-email@example.com
TESTRAIL_API_KEY=your-api-key-here
```

Get your API key from TestRail: **My Settings** → **API Keys**

### Configure Output Location

**Set a persistent default output path (recommended):**

```bash
# Absolute path (can be anywhere on your system)
python -m testrail_extractor.cli --set-output-path /Users/yourusername/Documents/TestRail-Exports

# Or relative path
python -m testrail_extractor.cli --set-output-path ../exports
```

This saves the location in `config.json` and uses it for all future extractions.

**View current configuration:**

```bash
python -m testrail_extractor.cli --show-config
```

## Usage

### Interactive Mode (Recommended)

```bash
python -m testrail_extractor.cli
```

Use keyboard to navigate:
- **↑ ↓** to navigate
- **SPACE** to select sections
- **ENTER** to confirm
- **Ctrl+C** to cancel

### Command-Line Mode

```bash
# Extract all test cases from a project
python -m testrail_extractor.cli --project-id 1

# Extract from specific section
python -m testrail_extractor.cli --project-id 1 --section-id 10

# Extract to a specific location (one-time)
python -m testrail_extractor.cli --project-id 1 --output /path/to/custom/folder

# List available projects
python -m testrail_extractor.cli --list-projects

# List sections in a project
python -m testrail_extractor.cli --project-id 1 --list-sections
```

## Output

Both JSON and CSV files are created with timestamps:
- `test_cases_YYYYMMDD_HHMMSS.json` - Complete test case data
- `test_cases_YYYYMMDD_HHMMSS.csv` - Flattened for spreadsheets

**Default location:** `./output/` directory

**Custom location options:**
1. Set persistent default: `--set-output-path /your/custom/path`
2. One-time custom location: `--output /your/custom/path`

## Quick Start Example

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up credentials
cp .env.example .env
# Edit .env with your TestRail URL, email, and API key

# 3. Run the interactive extractor
python -m testrail_extractor.cli

# 4. Use arrow keys to select project and sections
# 5. Files will be saved to ./output/ directory
```

## Troubleshooting

**Connection failed**
- Verify your `.env` file has correct credentials
- Check your API key from TestRail settings

**No test cases found**
- Verify the project ID with `--list-projects`
- Check section IDs with `--list-sections`

**Module errors**
- Run `pip install -r requirements.txt`

