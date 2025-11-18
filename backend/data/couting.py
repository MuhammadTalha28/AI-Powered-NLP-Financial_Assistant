import json

# Replace this path with your actual file path if different
file_path = r"data\data.json"

with open(file_path, "r", encoding="utf-8") as f:
    data = json.load(f)

qa_pairs = data.get("qa_pairs", {})

num_questions = len(qa_pairs)
num_answers = sum(1 for ans in qa_pairs.values() if ans.strip() != "")

print(f"Total questions: {num_questions}")
print(f"Total non-empty answers: {num_answers}")
