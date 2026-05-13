from llama_cpp import Llama
import os

model_path = "./models/Phi-3.5-mini-instruct-Q4_K_M.gguf"
print(f"Checking model at: {os.path.abspath(model_path)}")
print(f"Exists: {os.path.exists(model_path)}")

try:
    llm = Llama(
        model_path=model_path,
        n_ctx=512,
        n_threads=4,
        n_gpu_layers=0,
        verbose=True
    )
    print("Model loaded successfully!")
except Exception as e:
    print(f"Failed to load model: {e}")
