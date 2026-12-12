# Talent Market Scout Agent — Technical Write-up

**Author:** Pramod Jojan  
**Assessment:** Joveo AI Enablement Engineer Fellowship

## 1. Architecture and State Design

The agent uses Python, LangGraph, LangChain, Google Gemini, Adzuna Jobs API, Pydantic, Streamlit and Plotly.

The workflow separates requirement extraction, clarification, search planning, job retrieval, market analysis and structured report generation into modular stages.

The typed graph state maintains hiring requirements, clarification responses, search plans, retrieved postings, retry counts, analysis results and errors. This separation improves maintainability, debugging and traceability.

Gemini supports reasoning and structured output generation, while Adzuna provides real job-market data. Pydantic validates structured responses, and the Streamlit dashboard presents findings, salary benchmarks, skills, competitors and source evidence.

## 2. Human-in-the-Loop

The clarification workflow is designed to identify incomplete or ambiguous hiring requirements and ask targeted questions before conducting market research.

User responses are incorporated into the graph state before continuing the research workflow. Clear requests bypass unnecessary clarification.

The ambiguous-request pause and resume behaviour requires final end-to-end verification.

## 3. Failure Modes and Limitations

- Gemini free-tier rate limits can interrupt report generation.
- Limited salary disclosure reduces compensation benchmark reliability.
- Job postings represent advertised demand rather than the complete labour market.
- Broad search terms may retrieve partially relevant positions.
- LLM-generated insights require validation against source postings.

The application handles API errors through structured error responses rather than displaying raw exceptions or fabricated results.

A successful live test analysed 50 job postings for Senior Data Scientist positions in Bangalore. Salary disclosure coverage was only 8%, highlighting an important data limitation.

## 4. What's Next

With additional development time, I would introduce persistent checkpointing, intelligent caching, quota-aware scheduling, stronger relevance filtering, additional job-data sources and automated evidence validation.

I would also expand integration testing, improve salary normalization and introduce production monitoring for latency, API usage and report quality.