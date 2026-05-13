# 🚀 Google Colab Fine-Tuning Guide

Since you are in Google Colab right now, follow these exact steps to fine-tune your firewall model.

## 1. Files to Upload
You need to upload **two** files from your local machine to Colab.

| File on Your PC | Description | Where to find it |
|-----------------|-------------|------------------|
| `Google_Colab_Training.ipynb` | The training notebook | `agentic-firewall/risk_engine/` |
| `firewall_training.jsonl` | The training data | `agentic-firewall/training_data/combined/` |

> **Note:** If you haven't run the automation script yet, you might need to run `python scripts/auto_update.py` locally first to generate the `firewall_training.jsonl` file.

## 2. How to Upload in Colab

1.  **Open Colab:** Go to [colab.research.google.com](https://colab.research.google.com/).
2.  **Upload Notebook:** Click **File** > **Upload notebook** > **Browse** and select `Google_Colab_Training.ipynb`.
3.  **Connect GPU:**
    *   Click **Runtime** (top menu) > **Change runtime type**.
    *   Select **T4 GPU** (or better if available).
    *   Click **Save**.
4.  **Upload Data:**
    *   Click the **Folder Icon** 📁 on the left sidebar.
    *   Click the **Upload Icon** (page with an upward arrow).
    *   Select `firewall_training.jsonl`.
    *   *Wait for the upload circle to finish!*

## 3. Run Training

1.  Click **Runtime** > **Run all**.
2.  Scroll down to the last cell.
3.  It will take about **30-45 minutes** to train.

## 4. Download Result

When finished, the last cell will automatically prompt you to download a file named something like:
*   `mistral-7b-firewall-v2.Q4_K_M.gguf`

## 5. Install in Firewall

1.  Move the downloaded `.gguf` file to your local folder: `agentic-firewall/fine_tuned_weights/`
2.  Restart your firewall server.

**That's it! Your firewall is now smarter.**
