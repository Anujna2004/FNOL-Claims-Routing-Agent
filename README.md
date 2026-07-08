# FNOL Claims Processing & Routing Agent

A lightweight AI-assisted insurance claims processing agent that extracts key
information from First Notice of Loss (FNOL) documents, validates the extracted
data, identifies missing mandatory fields, detects duplicate claims, and routes
each claim to the appropriate workflow along with a clear explanation for the
decision.

## Why this is an Agent

Instead of relying only on fixed templates or keyword matching, the project
uses an LLM (Ollama Cloud - `gpt-oss`) to understand FNOL documents with
different layouts and writing styles. This allows the system to intelligently
extract information even when document formats vary.

The routing logic is intentionally **rule-based** rather than AI-driven. This
ensures every routing decision remains predictable, auditable and consistent.

Benefits of this approach:

- Identical inputs always produce identical routing decisions.
- Business rules remain transparent and easy to verify.
- Routing continues to work even if the LLM becomes unavailable.
- AI is used only where it adds value (document understanding), while critical
  business decisions remain deterministic.

---

## Duplicate Claim Detection

As an additional enhancement, the application checks whether the uploaded
policy number already exists in the processed claims log before routing the
claim.

If a duplicate policy number is found, the user is notified so that duplicate
processing can be avoided. This mimics a common validation step used in
real-world insurance claim processing systems.

---

## Excel Claims Log

Every processed claim is automatically stored in **claims_log.xlsx**.

Each record includes:

- Extracted claim fields
- Missing mandatory fields
- Recommended routing decision
- Reason for routing
- Extraction method used
- Processing timestamp

If the same policy number is processed again, the existing record is updated
instead of creating duplicate entries.

Even if Excel logging fails (for example, if the workbook is currently open),
the application continues processing without interruption.

---

## Project Structure

```text
fnol_agent/
├── schema.py          # Pydantic schema definitions
├── llm_client.py      # Ollama Cloud API wrapper
├── extractor.py       # LLM extraction + regex fallback
├── router.py          # Business routing engine
├── excel_logger.py    # Excel logging and duplicate claim detection
├── pipeline.py        # Complete processing pipeline
├── app.py             # Streamlit user interface
├── requirements.txt
├── .env.example
└── sample_fnols/
    ├── claim1_fasttrack.txt
    ├── claim2_missingfields.txt
    ├── claim3_investigation.txt
    └── claim4_injury.txt
```

---

## Full Documentation

For detailed information about the architecture, routing strategy, extraction
pipeline, and implementation details, refer to **GUIDE.md**.

---

## Running Test Cases

```bash
python3 test_runner.py
```

This executes all available sample FNOL documents and compares the generated
routing decision with the expected output.

---

## Installation

Create a virtual environment

```bash
python -m venv .venv
```

Activate it

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install required dependencies

```bash
pip install -r requirements.txt
```

Create the environment file

```bash
copy .env.example .env
```

---

## Ollama Cloud Configuration

This project uses **Ollama Cloud API** for intelligent document extraction.

Steps:

1. Create an Ollama account.
2. Generate an API key.
3. Copy `.env.example` to `.env`.
4. Add your API key.

Example

```env
OLLAMA_API_KEY=your_api_key_here
```

If the API key is unavailable or the service cannot be reached, the application
automatically switches to the regex-based extraction module so that processing
continues without interruption.

---

## Running from Command Line

```bash
python pipeline.py sample_fnols/claim1_fasttrack.txt
```

---

## Running the Streamlit Application

```bash
streamlit run app.py
```

Upload a TXT or PDF FNOL document and click **Process Claim** to view the
extracted fields, missing information, routing decision, duplicate claim
status, and reasoning.

---

## Routing Rules

The routing engine evaluates claims using the following priority order:

1. **Manual Review**
   - One or more mandatory fields are missing.

2. **Investigation Flag**
   - Description contains fraud-related keywords such as:
     - fraud
     - inconsistent
     - staged

3. **Specialist Queue**
   - Claim Type is **Injury**.

4. **Fast-track**
   - Estimated damage is below ₹25,000.

5. **Standard Review**
   - Applied when none of the above conditions are satisfied.

---

## Output Format

```json
{
  "extractedFields": {},
  "missingFields": [],
  "recommendedRoute": "",
  "reasoning": ""
}
```

---

## Reliability Features

The application has been designed to continue functioning even when unexpected
failures occur.

Supported failure handling includes:

- Missing or invalid Ollama API key
- Ollama Cloud service unavailable
- Invalid JSON returned by the model
- Automatic regex fallback
- PDF parsing failures
- Excel logging failures
- Duplicate claim detection before processing

These safeguards ensure the application remains stable throughout the complete
claim processing workflow.

---

## Future Enhancements

Potential improvements include:

- OCR support for scanned documents
- Dashboard with claim analytics
- Policy validity verification
- Batch processing of multiple FNOL files
- Image-based damage verification
- Email notifications for routed claims