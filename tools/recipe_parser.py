"""
## Recipe Parser Implementation Details

### HTML Processing Pipeline

The `recipe_parser.py` tool uses a hybrid approach to minimize token usage while maintaining accuracy:

#### Step 1: Fetch HTML
- Use `requests` or `httpx` to fetch the webpage
- Handle timeouts and errors gracefully

#### Step 2: Pre-process with BeautifulSoup
Remove unnecessary elements to reduce token count:
- Remove: `<script>`, `<style>`, `<nav>`, `<footer>`, `<aside>`, `<header>`
- Remove: ads, comments, social media widgets
- Try to identify main content area (look for `<article>`, `<main>`, or class containing "recipe")

#### Step 3: Convert to Clean Text with html2text
- Use `html2text` library to convert HTML to readable text/Markdown
- Configuration:
  - `ignore_links=False` - Keep links for source tracking
  - `body_width=0` - No line wrapping
  - Strip unnecessary whitespace
- **Token Reduction**: Raw HTML (10-50KB) → Clean text (2-5KB)

#### Step 4: LLM-Based Extraction
- Pass cleaned text to Bedrock Nova Lite with structured prompt
- Prompt example: "Extract all recipe ingredients with their quantities and units from this text. Return as JSON."
- Parse LLM response into structured data

#### Step 5: Return Structured Data
```python
{
    "recipe_title": "Chocolate Chip Cookies",
    "source_url": "https://example.com/recipe",
    "ingredients": [
        {"name": "all-purpose flour", "quantity": 2.0, "unit": "cups"},
        {"name": "butter", "quantity": 1.0, "unit": "cup"},
        {"name": "salt", "quantity": "to taste", "unit": None},
        {"name": "eggs", "quantity": 2, "unit": "whole"}
    ]
}
```
"""