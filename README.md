# TestRail Test Case Extractor

A simple Python CLI tool to extract test case details from TestRail.

## Features

- Interactive keyboard navigation for project and section selection
- Extract all test cases from a project or specific sections
- Export to both JSON and CSV formats
- Configurable output paths
- Automatic pagination for large test case sets

## Prerequisites

- Python 3.7 or higher
- TestRail account with API access
- API key from TestRail (**My Settings** → **API Keys**)

## Getting Started

Follow these steps to set up and run the tool:

### 1. Clone or Download the Repository

```bash
cd /path/to/TestRail-Test-Case-Extractor
```

### 2. Create a Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv
```

### 3. Activate the Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your terminal prompt.

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up TestRail Credentials

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit the `.env` file with your credentials:

```
TESTRAIL_URL=https://yourcompany.testrail.io
TESTRAIL_USER=your-email@example.com
TESTRAIL_API_KEY=your-api-key-here
```

### 6. Run the Tool

**List available projects:**
```bash
python -m testrail_extractor.cli --list-projects
```

**Extract test cases from a project:**
```bash
python -m testrail_extractor.cli --project-id <PROJECT_ID>
```

**Try interactive mode (if terminal supports it):**
```bash
python -m testrail_extractor.cli
```

### 7. Deactivate Virtual Environment (when done)

```bash
deactivate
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

Complete setup and run sequence:

```bash
# Navigate to project directory
cd /path/to/TestRail-Test-Case-Extractor

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up credentials
cp .env.example .env
# Edit .env with your TestRail URL, email, and API key

# List available projects
python -m testrail_extractor.cli --list-projects

# Extract test cases from a project (replace PROJECT_ID with actual ID)
python -m testrail_extractor.cli --project-id PROJECT_ID

# Files will be saved to ./output/ directory
# When done, deactivate virtual environment
deactivate
```

For detailed explanations, see the [Getting Started](#getting-started) section above.

## Troubleshooting

**Connection failed**
- Verify your `.env` file has correct credentials
- Check your API key from TestRail settings

**No test cases found**
- Verify the project ID with `--list-projects`
- Check section IDs with `--list-sections`

**Module errors**
- Run `pip install -r requirements.txt`

