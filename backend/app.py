from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import T5Tokenizer, T5ForConditionalGeneration
import torch
import json
import re
from difflib import get_close_matches
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from flask_caching import Cache
from flask_limiter import Limiter

app = Flask(__name__)
CORS(app, supports_credentials=True, resources={r"/chat": {"origins": "http://localhost:3000"}})

cache = Cache(app, config={'CACHE_TYPE': 'SimpleCache'})
limiter = Limiter(app=app, key_func=lambda: request.remote_addr)

# Load QA data
with open('data/data.json') as f:
    qa_data = json.load(f)["qa_pairs"]

# Prepare TF-IDF vectors
questions = list(qa_data.keys())
answers = list(qa_data.values())
vectorizer = TfidfVectorizer().fit(questions)
question_vectors = vectorizer.transform(questions)

# Load trained FLAN-T5 model
tokenizer = T5Tokenizer.from_pretrained("./flan_t5_qa_model")
model = T5ForConditionalGeneration.from_pretrained("./flan_t5_qa_model")
model.eval()

def find_best_match(question):
    if question in qa_data:
        return qa_data[question]
    
    matches = get_close_matches(question, questions, n=1, cutoff=0.75)
    if matches:
        return qa_data[matches[0]]
    
    input_vector = vectorizer.transform([question])
    similarities = cosine_similarity(input_vector, question_vectors)
    best_match_idx = np.argmax(similarities)
    
    if similarities[0, best_match_idx] > 0.3:
        return answers[best_match_idx]
    
    return None

def split_questions(text):
    raw_questions = [q.strip() for q in re.split(r'\?|\d+\.', text)]
    processed_questions = []
    for q in raw_questions:
        if q:
            sub_questions = re.split(r'\s*\b(?:and|also)\b\s*', q, flags=re.IGNORECASE)
            processed_questions.extend([sq.strip() for sq in sub_questions if sq.strip()])
    return processed_questions

def generate_answer_t5(question):
    prompt = f"Answer the question: {question}"
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, padding=True).to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_length=64,
            num_beams=4,
            early_stopping=True
        )
    
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()

def process_question(question):
    match = find_best_match(question)
    if match:
        return match
    
    generated_answer = generate_answer_t5(question)
    
    if generated_answer:
        return generated_answer
    
    # Fallback if T5 fails
    user_words = set(question.lower().split())
    best_score = 0
    best_response = None

    for answer in answers:
        answer_words = set(answer.lower().split())
        common_words = user_words.intersection(answer_words)
        score = len(common_words)

        if score > best_score and score > 0:
            best_score = score
            best_response = answer

    return best_response if best_response else "I couldn't find relevant information in my knowledge base."

@app.route('/chat', methods=['POST', 'OPTIONS'])
@limiter.limit("10 per minute")
def chat():
    if request.method == 'OPTIONS':
        return '', 200  # Respond to CORS preflight

    try:
        user_input = request.json.get('message', '').strip()
        if not user_input:
            return jsonify({"response": "Please enter a valid question."})

        questions = split_questions(user_input)
        if not questions:
            return jsonify({"response": "Please enter a valid question."})

        if len(questions) > 1:
            responses = [process_question(q) for q in questions]
            return jsonify({"responses": responses})
        else:
            response = process_question(questions[0])
            return jsonify({"response": response})

    except Exception as e:
        app.logger.error(f"Error processing request: {str(e)}")
        return jsonify({"error": "Service temporarily unavailable"}), 500

if __name__ == '__main__':
    app.run(port=50001, debug=True)