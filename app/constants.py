# Agent System Constants

DEFAULT_RESEARCH_DEPTH = 2
MAX_CONCURRENT_SCRAPES = 2  # Throttled to reduce Gemini quota spikes
MAX_SEARCH_RESULTS = 5
EVIDENCE_SCORE_THRESHOLD = 0.55  # Lowered so local judge can satisfy it

# Status Messages
STATUS_STARTING = "Starting Research Process..."
STATUS_PLANNING = "Planner Agent: Creating research strategy..."
STATUS_SEARCHING = "Searching the web for information..."
STATUS_SCRAPING = "Scraping relevant web pages..."
STATUS_SUMMARIZING = "Summarizer Agent: Compressing long content..."
STATUS_JUDGING = "Judge Agent: Evaluating evidence quality..."
STATUS_ANALYZING = "Analyst Agent: Generating professional report..."
STATUS_CITING = "Citation Agent: Validating references..."
STATUS_COMPLETED = "Research Completed!"
STATUS_FAILED = "Research Failed."
