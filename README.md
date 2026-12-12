# AI Hiring Market Intelligence Agent

An AI-powered recruitment intelligence system that transforms
natural language hiring requirements into structured,
evidence-based market research and actionable hiring recommendations.

Developed for the Joveo AI Enablement Engineer Fellowship.

## 1. Project Overview

Recruiters and hiring managers often struggle to understand
market demand, salary expectations, competing employers,
and the technical skills required for specific roles.

This project automates hiring market research using
Google Gemini, LangChain, LangGraph, and real-world job
postings retrieved through the Adzuna Jobs API.

The agent understands hiring requirements, identifies missing
information, retrieves relevant job postings, analyses market
trends, and generates structured hiring intelligence reports.

## 2. Key Features

- Natural language hiring requirements
- AI-powered requirement extraction
- Human-in-the-loop clarification
- Automated search planning
- LangChain tool calling
- Real-world job data retrieval
- LangGraph workflow orchestration
- Job posting deduplication
- Adaptive search and retry mechanism
- Batch-based AI analysis
- Salary benchmarking
- Technical skills analysis
- Competitor hiring analysis
- Evidence-based market insights
- Confidence levels and source job IDs
- Structured hiring recommendations
- Hiring outlook assessment
- Interactive Streamlit dashboard
- API error and rate-limit handling

## 3. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Google Gemini | AI reasoning and analysis |
| LangChain | LLM integration and tool calling |
| LangGraph | Agent workflow orchestration |
| Adzuna API | Real-world job market data |
| Pydantic | Structured data validation |
| Pandas | Data processing and analysis |
| Plotly | Interactive visualizations |
| Streamlit | Web application |
| Pytest | Automated testing |
| Python-dotenv | Environment configuration |

## 4. Agent Architecture

```mermaid
flowchart TD
    A[Hiring Requirement] --> B[Extract Requirements]
    B --> C{Clarification Needed?}
    C -->|Yes| D[Ask User Questions]
    D --> E[Resume Agent]
    E --> F[Create Search Plan]
    C -->|No| F
    F --> G[Adzuna Jobs API]
    G --> H{Sufficient Data?}
    H -->|No| I[Adaptive Search Retry]
    I --> G
    H -->|Yes| J[Market Analysis]
    J --> K[Generate Market Brief]
    K --> L[Streamlit Dashboard]
```

## 5. Project Structure

```text
AI-Hiring-Market-Intelligence/
|
|-- agent/
|   |-- __init__.py
|   |-- graph.py
|   |-- nodes.py
|   |-- prompts.py
|   |-- state.py
|   |-- llm.py
|   |-- tool_calling.py
|
|-- models/
|   |-- __init__.py
|   |-- schemas.py
|
|-- tools/
|   |-- __init__.py
|   |-- jobs_api.py
|
|-- utils/
|   |-- __init__.py
|   |-- batch_analysis.py
|   |-- error_handler.py
|   |-- market_analysis.py
|   |-- salary.py
|   |-- skills.py
|
|-- tests/
|   |-- test_error_handler.py
|
|-- samples/
|-- app.py
|-- config.py
|-- check_apis.py
|-- test_agent.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
|-- WRITEUP.md
```

## 6. Installation and Setup

### Prerequisites

- Python
- Google Gemini API key
- Adzuna Application ID
- Adzuna Application Key

### Create a Virtual Environment

```bash
python -m venv venv
```

### Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## 7. Environment Configuration

Create a `.env` file in the project root using
`.env.example` as a reference.

```env
GOOGLE_API_KEY=your_google_api_key
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
GEMINI_MODEL=gemini-3.8-flash
```

Use a Gemini model available to your API project.

API credentials can be obtained from:

- Google AI Studio: https://aistudio.google.com/
- Adzuna Developer Portal: https://developer.adzuna.com/

Never commit the `.env` file or expose API credentials.

## 8. Verify API Connections

```bash
python check_apis.py
```

Expected successful output:

```text
Gemini API connected successfully.
Adzuna API connected successfully.
All API connections successful!
```

## 9. Run the Application

```bash
python -m streamlit run app.py
```

Open the application in your browser:

http://localhost:8501

## 10. Example Hiring Request

```text
Hire a Senior Data Scientist in Bangalore,
India, on-site, with salary benchmarks in INR.
```

The agent processes the request, retrieves relevant
job postings, analyses hiring market conditions,
and generates a structured market intelligence report.

## 11. Market Intelligence Dashboard

The dashboard provides the following sections:

### Market Research Overview

- Number of jobs analysed
- Search retry count
- Hiring outlook
- Executive summary

### Market Insights

- Evidence-based findings
- Confidence levels
- Evidence counts
- Source job IDs

### Salary and Skills

- Available salary benchmarks
- Salary reporting coverage
- Recommended technical skills
- Skills demand analysis

### Competitor Analysis

- Hiring companies
- Employer distribution
- Hiring activity within the retrieved sample

### Job Postings

- Job titles
- Company names
- Locations
- Available salary information
- Original job posting links

### Run Notes

- Clarification questions and answers
- Search retries
- Assumptions
- Data limitations

## 12. Observed Live Execution

A live execution was completed for a Senior Data
Scientist hiring requirement in Bangalore, India.

| Metric | Observed Result |
|--------|-----------------|
| Jobs analysed | 50 |
| Search retries | 0 |
| Hiring outlook | Competitive |
| Reported median salary | INR 2,600,000 |
| Salary reporting coverage | 8% |

The report identified demand for Machine Learning,
Generative AI, Large Language Models, and RAG.

These results represent a specific live execution
and may change as job market data changes.

The low salary reporting coverage limits the
reliability of the observed salary benchmark.

## 13. Testing

Run the automated error-handling tests:

```bash
python -m pytest tests/test_error_handler.py -v
```

Verified test results:

- Rate-limit error detection: PASSED
- Rate-limit message validation: PASSED
- Unknown error handling: PASSED
- Error response structure: PASSED

Total: 4 tests passed.

Run the command-line agent:

```bash
python test_agent.py
```

End-to-end report generation has been demonstrated
using live Gemini and Adzuna API connections.

Additional live clarification and retry scenarios
require further verification.

## 14. Error Handling

The application handles API failures and displays
user-friendly error messages.

Error handling includes:

- API rate-limit errors
- Authentication failures
- Unexpected API errors

When Gemini API quota is exhausted, the application
displays an error instead of presenting fabricated
market research results.

## 15. Limitations

- Gemini API usage is subject to rate limits.
- Adzuna data availability varies by location and role.
- Not all job postings disclose salary information.
- Predicted salaries may differ from employer salaries.
- Job postings do not represent the entire labour market.
- Hiring outlook is an indicative assessment, not a
  guaranteed measure of hiring difficulty.
- AI-generated findings should be reviewed before
  making recruitment decisions.

## 16. Future Improvements

- Additional job market data sources
- Persistent research history
- API response caching
- Token usage and cost monitoring
- Improved salary normalization
- Expanded automated test coverage
- Production deployment
- Multi-user authentication

## 17. Author

**Pramod Jojan**

AI Hiring Market Intelligence Agent

Developed for the Joveo AI Enablement Engineer Fellowship.