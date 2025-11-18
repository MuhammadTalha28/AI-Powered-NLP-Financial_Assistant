import json
import torch
from transformers import T5Tokenizer, T5ForConditionalGeneration
from difflib import SequenceMatcher

# === Settings ===
MODEL_PATH = "./flan_t5_qa_model"
TEST_FILE = "data/test_data.json"
SIMILARITY_THRESHOLD = 0.75  # You can adjust this
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# === Load Model & Tokenizer ===
tokenizer = T5Tokenizer.from_pretrained(MODEL_PATH)
model = T5ForConditionalGeneration.from_pretrained(MODEL_PATH)
model.to(DEVICE)
model.eval()

# === Load Test Data ===
with open(TEST_FILE, "r", encoding="utf-8") as f:
    qa_pairs = json.load(f)["qa_pairs"]

questions = list(qa_pairs.keys())
true_answers = list(qa_pairs.values())

# === Utility: Similarity Check ===
def is_similar(pred, expected, threshold=SIMILARITY_THRESHOLD):
    return SequenceMatcher(None, pred.strip().lower(), expected.strip().lower()).ratio() >= threshold

# === Evaluate ===
correct = 0
total = len(questions)

print("🔍 Starting model accuracy test...\n")

for i, question in enumerate(questions):
    input_text = f"Answer the question: {question}"
    inputs = tokenizer(input_text, return_tensors="pt", truncation=True, padding="max_length", max_length=128)
    inputs = {k: v.to(DEVICE) for k, v in inputs.items()}

    with torch.no_grad():
        output_ids = model.generate(**inputs)
    prediction = tokenizer.decode(output_ids[0], skip_special_tokens=True)

    expected = true_answers[i]

    match = is_similar(prediction, expected)
    if match:
        correct += 1

    print(f"Q{i+1}: {question}")
    print(f"✅ Expected: {expected}")
    print(f"🤖 Predicted: {prediction}")
    print("✔️ Match\n" if match else "❌ Mismatch\n")

# === Results ===
accuracy = (correct / total) * 100
print(f"🎯 Final Model Accuracy: {accuracy:.2f}% ({correct}/{total})")
