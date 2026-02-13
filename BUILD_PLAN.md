# Recipe Agent Build Plan

## Project Overview
A CLI-based recipe aggregation agent using Amazon Agent Core that searches the web for recipes, normalizes ingredients into ratios, and produces an averaged recipe with metadata.

---

## Architecture

### Core Components

1. **Main CLI Interface** (`main.py`)
   - Accept food type as command-line argument
   - Initialize agent and orchestrate workflow
   - Display final averaged recipe to user

2. **Agent Setup** (`src/agent_setup.py`)
   - Configure Amazon Agent Core with Bedrock Nova Lite
   - Register tools with the agent
   - Handle agent execution loop

3. **Configuration** (`src/config.py`)
   - Model settings (Nova Lite)
   - AWS region configuration
   - Application settings

4. **Tools** (`tools/`)
   - **Web Search Tool** (`web_search.py`): Search for recipes using DuckDuckGo or Tavily
   - **Recipe Parser Tool** (`recipe_parser.py`): Extract recipe data from web pages using LLM-based parsing
   - **Unit Converter Tool** (`unit_converter.py`): Convert ingredient measurements to common units
   - **Recipe Storage Tool** (`storage.py`): Save recipes to Excel file
   - **Recipe Aggregator Tool** (`recipe_aggregator.py`): Calculate averaged recipe with ratios

5. **Data Models** (`src/recipe.py`)
   - Recipe dataclass (ingredients, quantities, units, source URL)
   - Ingredient dataclass (name, quantity, unit, ratio)

6. **Storage Manager** (`src/excel_manager.py`)
   - Manage Excel file with multiple sheets
   - Handle reading/writing recipe data
   - Track recipes by food type

---

## Workflow

```
User Input (CLI) 
    ↓
Agent receives task: "Find recipes for [food]"
    ↓
Agent calls Web Search Tool → Gets URLs
    ↓
Agent calls Recipe Parser Tool (for each URL) → Extracts recipe data
    ↓
Agent calls Unit Converter Tool → Normalizes measurements
    ↓
Agent converts to ratios (using largest quantity as base)
    ↓
Agent calls Recipe Aggregator Tool → Averages ratios across recipes
    ↓
Agent calls Recipe Storage Tool → Saves to Excel
    ↓
Agent returns final recipe to CLI → Display to user
```

---

## Technical Specifications

### Dependencies
- `amazon-agent-core` - Agent framework
- `boto3` - AWS SDK for Bedrock
- `requests` / `httpx` - HTTP requests
- `beautifulsoup4` - HTML parsing and cleanup
- `html2text` - Convert HTML to clean text/Markdown
- `openpyxl` - Excel file handling
- `pandas` - Data manipulation
- `pydantic` - Data validation
- `duckduckgo-search` - Free web search (or Tavily API as alternative)

### AWS Configuration
- Model: `amazon.nova-lite-v1:0`
- Region: `us-east-1` (default, configurable)
- Credentials: Will need to be configured via AWS CLI or environment variables

### Web Search API
- Use **DuckDuckGo** via `duckduckgo-search` library (free, no API key required)
- Alternative: **Tavily Search API** (paid but high quality, commonly used with Agent Core)
- Can leverage existing web search tool from Amazon Bedrock Agent samples repository

### Data Processing Rules

1. **Unit Conversion**:
   - Convert all volumes to cups (tsp → tbsp → cups)
   - Convert all weights to grams
   - Keep counts as-is (e.g., "2 eggs")

2. **Ratio Calculation**:
   - Find ingredient with highest quantity in each recipe
   - Divide all quantities by this max value
   - Store ratios as unitless numbers

3. **Ingredient Handling**:
   - **Common ingredients** (appear in all recipes): Average ratios normally
   - **Rare ingredients** (appear in some): Note frequency and conditional average
   - **Salt**: Always output as "to taste" (don't process)
   - **Garnishes/optional**: Flag and include frequency

4. **Averaging Logic**:
   - For common ingredients: `avg_ratio = sum(ratios) / num_recipes`
   - For rare ingredients: `avg_ratio = sum(ratios) / num_appearances` + frequency note

---

## File Structure

```
recipe_agent/
├── main.py                          # CLI entry point
├── requirements.txt                 # Dependencies
├── README.md                        # Setup and usage instructions
├── .env.example                     # AWS credentials template
├── recipes.xlsx                     # Generated recipe database
├── src/
│   ├── __init__.py
│   ├── config.py                   # Configuration (model, region, etc.)
│   ├── agent_setup.py              # Agent initialization
│   ├── recipe.py                   # Data models
│   └── excel_manager.py            # Excel file operations
└── tools/
    ├── __init__.py
    ├── web_search.py               # Search tool
    ├── recipe_parser.py            # Parse HTML for recipes
    ├── unit_converter.py           # Unit conversion logic
    ├── recipe_aggregator.py        # Averaging logic
    └── storage.py                  # Excel storage tool
```

---

## Output Format

### Terminal Output Example:
```
Searching for recipes: "chocolate chip cookies"

[Agent] Using tool: web_search
[Agent] Found 8 recipe URLs

[Agent] Using tool: recipe_parser
[Agent] Parsing recipe 1/8...
[Agent] Parsing recipe 2/8...
[Agent] Parsing recipe 3/8...
[Agent] Parsing recipe 4/8...
[Agent] Parsing recipe 5/8...
[Agent] Parsing recipe 6/8...
[Agent] Parsing recipe 7/8...
[Agent] Parsing recipe 8/8...

[Agent] Using tool: unit_converter
[Agent] Normalizing ingredient measurements...

[Agent] Using tool: recipe_aggregator
[Agent] Calculating averaged recipe with ratios...

[Agent] Using tool: storage
[Agent] Saving recipes to Excel file...

=== AVERAGED RECIPE: Chocolate Chip Cookies ===
Based on 8 recipes

Ingredients (normalized ratios):
- 2.0 cups all-purpose flour
- 1.0 cup butter
- 0.75 cups white sugar
- 0.75 cups brown sugar
- 2.0 eggs
- 1.0 tsp vanilla extract
- 1.0 tsp baking soda
- 0.5 tsp salt (or to taste)
- 2.0 cups chocolate chips

Rare/Optional Ingredients (appeared in some recipes):
- 1.0 tsp cinnamon (appeared in 3/8 recipes)
- 0.5 cups walnuts (appeared in 2/8 recipes)

Recipe saved to: recipes.xlsx (sheet: chocolate_chip_cookies)
```

### Excel Format:
| source | flour | butter | white_sugar | brown_sugar | eggs | vanilla | baking_soda | salt | chocolate_chips | cinnamon | walnuts |
|--------|-------|--------|-------------|-------------|------|---------|-------------|------|-----------------|----------|---------|
| url1   | 2.0   | 1.0    | 0.75        | 0.75        | 2    | 1       | 1           | taste| 2.0             | 1.0      | 0        |
| url2   | 2.5   | 1.0    | 1.0         | 0.5         | 2    | 1       | 1           | taste| 2.5             | 0        | 0.5      |
| ...    | ...   | ...    | ...         | ...         | ... | ...     | ...         | ...  | ...             | ...      | ...      |
| AVERAGE| 2.0   | 1.0    | 0.75        | 0.75        | 2    | 1       | 1           | taste| 2.0             | 0.375*   | 0.125*   |

*with frequency notes

---

## Implementation Phases

### Phase 1: Project Setup
- Initialize Python project structure
- Set up dependencies
- Create configuration files
- Add AWS credential setup instructions

### Phase 2: Basic Tools
- Implement web search tool
- Implement recipe parser (basic HTML extraction)
- Implement unit converter tool

### Phase 3: Agent Integration
- Set up Amazon Agent Core with Bedrock
- Register tools with agent
- Create basic agent loop

### Phase 4: Data Processing
- Implement ratio calculation logic
- Implement recipe aggregator
- Handle edge cases (rare ingredients, salt, garnishes)

### Phase 5: Storage & Output
- Implement Excel manager
- Create storage tool for agent
- Format terminal output

### Phase 6: Testing & Refinement
- Test with various food types
- Refine parsing logic
- Handle errors gracefully

---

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

### Benefits of This Approach

1. **Token Reduction**: 80-90% reduction in token usage compared to raw HTML
2. **Better LLM Performance**: Clean text improves extraction accuracy
3. **Cost Savings**: Fewer tokens = lower Bedrock API costs
4. **Faster Processing**: Less data to send/receive
5. **Production-Ready**: Both BeautifulSoup and html2text are mature, well-tested libraries

### Alternative Approaches Considered

- **Pure Heuristic Parsing**: Too brittle, breaks on unusual formats
- **Raw HTML to LLM**: Too expensive, too many tokens
- **Hybrid (Selected)**: Best balance of cost, accuracy, and reliability

---

## Requirements Summary

### Functional Requirements
1. Accept food type via CLI
2. Search web for recipes (parse general websites)
3. Extract recipe data from HTML
4. Convert units using dedicated tool
5. Normalize ingredients to ratios
6. Handle rare/optional ingredients with frequency tracking
7. Always output salt as "to taste"
8. Store all recipes in single Excel file (separate sheets per food type)
9. Display averaged recipe with metadata in terminal

### Non-Functional Requirements
1. Use Amazon Bedrock Nova Lite model
2. Python-based implementation
3. Modular but simple architecture
4. Handle wildly different ingredient sets gracefully

---

## Notes
- Salt is always "to taste" and not processed numerically
- Pepper and other seasonings are treated like regular ingredients
- Rare ingredients are tracked with frequency metadata
- Each food type gets its own sheet in the Excel file
- Source URLs are stored as a column in the dataframe
- The agent should be able to call tools as needed to accomplish the task
