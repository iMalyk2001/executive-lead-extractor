# Executive Contact Extraction Tool

An automated pipeline that resolves CEO and President names from a list of company email domains using parallel web scraping, multi-source fallback logic, and NLP-based name extraction.

## What It Does

Given a list of company emails, the tool:

1. Extracts the domain from each email
2. Constructs targeted search queries (e.g. *"Who is CEO of company.com"*)
3. Searches two search engines **concurrently** using Python multithreading
4. Scrapes results across multiple sources in priority order:
   - Search engine AI answer snippets
   - LinkedIn profiles
   - Company websites
   - RocketReach
   - ZoomInfo
5. Applies **SpaCy NLP** named-entity recognition to extract clean person names from unstructured text
6. Outputs structured `name + email` pairs to a file
7. Tracks and reports success/failure rates in real time

## Tech Stack

- **Python** — core language
- **Selenium** — browser automation and dynamic page scraping
- **SpaCy** (`en_core_web_trf`) — NLP named-entity recognition
- **Threading** — parallel search execution across two browser instances
- **Regex** — email parsing and text cleaning
- **Firefox WebDriver** — headless-compatible browser automation

## How to Run

### 1. Install dependencies

```bash
pip install selenium spacy
python -m spacy download en_core_web_trf
```

### 2. Prepare your input file

Create a plain text file with one email per line:

```
contact@somecompany.com
info@anotherbusiness.org
admin@university.edu
```

### 3. Update file paths

In the script, update these variables to match your system:

```python
firefox_path = r'path/to/firefox.exe'
file_path = r'path/to/your/input.txt'
output_file = r'path/to/your/output.txt'
```

### 4. Run the script

```bash
python parallel-search-script.py
```

## Output

Results are saved to your specified output file in the format:

```
FirstName LastName
email@domain.com

FirstName LastName
email@domain.com
```

Real-time progress is also printed to the console:

```
1: John Smith
   john@smithco.com
Successful: 85.00%  Failed: 15.00%
```

## Notes

- The script launches two Firefox instances to run searches in parallel, doubling throughput
- `.edu` domains automatically query for *President* instead of *CEO*
- Name cleaning filters out titles (Dr, Mr, Sr, Jr) and honorifics (OBE, MBE, etc.)
- Both search engine URLs can be swapped out for any SearX instance
