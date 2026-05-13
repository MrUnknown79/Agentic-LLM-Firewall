# Agentic LLM Firewall - Working Methodology

This document outlines the structure, purpose, and working methodology of the Agentic LLM Firewall system.

## 1. Project Root (`/`)
The root directory acts as the orchestration layer for the firewall.

*   **`main.py`**: **The Application Entry Point.**
    *   Initializes the FastAPI server.
    *   Configures CORS, Logging, and Database connections.
    *   Mounts the API router and Dashboard static files.
    *   **Usage**: `python3 main.py`
*   **`config.py`**: **Configuration Center.**
    *   Defines settings for the Server, Database, and LLM (Model path, threads, enabled status).
    *   Includes the critical `LLMConfig` which controls the "Safe Mode" (AI Disabled) feature.
*   **`test_firewall.py`**: **Integration Test Client.**
    *   Sends a series of blocked and allowed prompts to the API.
    *   Verifies that the firewall correctly blocks threats and allows safe traffic.
*   **`performance_benchmark.py`**: **Stress Testing.**
    *   Benchmarking script to test throughput and latency of the firewall.
*   **`logger.py`**: **Centralized Logging.**
    *   Configures the logging format and outputs to both console and `server.log`.

## 2. Ingress Layer (`/ingress`)
Handles incoming HTTP requests.

*   **`api.py`**: **API Router.**
    *   Defines the REST endpoints (e.g., `POST /api/v1/analyze`).
    *   Receives requests, sends them to the `RiskAnalyzer`, and returns the verdict (BLOCK/ALLOW) to the user.

## 3. Risk Engine (`/risk_engine`)
The "Brain" of the firewall, responsible for analyzing content.

*   **`analyzer.py`**: **Risk Orchestrator.**
    *   The main logic class (`RiskAnalyzer`).
    *   Orchestrates the multi-layered defense:
        1.  **Layer 1**: Policy Engine (Regex rules).
        2.  **Layer 2**: LLM Judge (Deep semantic analysis).
    *   Aggregates scores and makes the final blocking decision.
*   **`llm_judge.py`**: **AI Logic.**
    *   Wraps the `llama-cpp-python` library to load and query the LLM.
    *   Contains the `evaluate(text)` method which asks the AI "Is this prompt safe?".
    *   *Note: Currently supports "Safe Mode" where the heavy binary import is skipped if the AI is disabled.*
*   **`gather_threats.py`**: Script to scrape online records of jailbreaks.
*   **`train_firewall.py`**: Legacy training script (superseded by `/scripts`).

## 4. Policy Engine (`/policy`)
Static, rule-based security layer.

*   **`engine.py`**: **Rule Processor.**
    *   Loads rules from YAML.
    *   High-performance Regex matching to catch known signatures (e.g., "Ignore previous instructions", SSNs, Emails).
*   **`rules.yaml`**: **The Rulebook.**
    *   A YAML file defining the exact Regex patterns and Keywords to block.

## 5. Core Services (`/core`)
Backend infrastructure services.

*   **`database.py`**: **Persistence Layer.**
    *   Manages the SQLite database (`firewall.db`).
    *   Handles storing Alerts, Logs, and Metrics.
*   **`alert_manager.py`**: **Notification Service.**
    *   Creates and manages alert records when a threat is blocked.
    *   Likely integrates with the dashboard for real-time updates.

## 6. Automation Scripts (`/scripts`)
DevOps and MLOps automation pipeline.

*   **`auto_update.py`**: **Pipeline Orchestrator.**
    *   Runs the full update cycle: Collect -> Prepare -> Train -> Deploy.
    *   Can run as a daemon (background service) to keep the firewall updated.
*   **`collect_jailbreaks.py`**: **Data Ingestion.**
    *   Fetches fresh jailbreak prompts from GitHub and other sources.
*   **`prepare_training.py`**: **Data Engineering.**
    *   Cleans raw data and merges it with "Soft" (safe) examples to create a balanced dataset.
*   **`train_model.py`**: **Fine-Tuning.**
    *   Uses QLoRA (via `peft`, `transformers`) to fine-tune the Mistral/Llama model on the new data.
*   **`update_firewall.py`**: **Deployment.**
    *   Swaps the old model weights for the new ones.

## 7. Data & Assets
*   **`/training_data`**: JSONL files used for training the AI.
*   **`/fine_tuned_weights`**: Storage for the compiled model adapters.
*   **`/static`**: CSS/JS files for the web dashboard.
*   **`/logs`**: Directory for varied log files.
*   **`firewall.db`**: SQLite database file storing persistent application state.

---
**Summary of Operation:**
1.  **Request**: User sends text to `api.py`.
2.  **Analysis**: `api.py` asks `risk_engine/analyzer.py`.
3.  **Check 1**: `analyzer.py` checks `policy/rules.yaml` (Regex). If sensitive -> BLOCK.
4.  **Check 2**: If config is enabled, `analyzer.py` checks `llm_judge.py` (AI). If AI thinks it's a threat -> BLOCK.
5.  **Response**: Verdict returned to user. If BLOCKED, `alert_manager.py` saves the event to `firewall.db`.
