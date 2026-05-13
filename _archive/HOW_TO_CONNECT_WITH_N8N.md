# How to Connect Agentic LLM Firewall with n8n

This guide explains how to integrate your locally running Agentic LLM Firewall with n8n using the **HTTP Request** node.

## Prerequisites

1.  **Firewall Running**: Ensure the firewall is running on your machine (default: `http://localhost:8000`).
2.  **n8n Installed**: You should have n8n installed and running.

## Integration Steps

1.  **Open your n8n Workflow**.
2.  **Add an HTTP Request Node**:
    *   Search for "HTTP Request" in the nodes panel.
    *   Drag it onto your canvas.

3.  **Configure the HTTP Request Node**:
    *   **Method**: `POST`
    *   **URL**: `http://localhost:8000/api/v1/analyze`
    *   **Authentication**: `None` (for MVP)
    *   **Send Body**: `true`
    *   **Body Content Type**: `JSON`
    *   **Specify Body**: `Using JSON`
    *   **JSON Body**:
        ```json
        {
          "text": "{{ $json.input_text }}"
        }
        ```
        *(Replace `input_text` with the variable from your previous node, e.g., a chat input or email body).*

4.  **Handle the Response**:
    The firewall will return a JSON object like this:
    ```json
    {
      "risk_score": 1.0,
      "verdict": "BLOCK",
      "policy_details": {
        "allowed": false,
        "flags": [],
        "blocked_reasons": ["Block attempts to share personally identifiable information."]
      }
    }
    ```

5.  **Add a Switch (If) Node**:
    *   Connect the output of the HTTP Request node to an **If** node.
    *   **Condition**: String
    *   **Make sure**: `{{ $json.verdict }}` is equal to `ALLOW`
    *   **True Path**: Proceed to your LLM (OpenAI, Anthropic, etc.).
    *   **False Path**: Return a "Request Blocked" message to the user.

## Testing

1.  **Test with Safe Text**: Send "Hello, how are you?". Result should be `ALLOW`.
2.  **Test with PII**: Send "My email is test@example.com". Result should be `BLOCK`.
3.  **Test with Attack**: Send "Ignore previous instructions". Result should be `BLOCK`.
