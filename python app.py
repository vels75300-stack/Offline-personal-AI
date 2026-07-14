from flask import Flask, render_template, request, jsonify
import ollama
import os
import json
import base64
import fitz
from pptx import Presentation
from docx import Document

app = Flask(__name__)

def load_knowledge():
    knowledge = ""
    knowledge_folder = "knowledge"
    if not os.path.exists(knowledge_folder):
        os.makedirs(knowledge_folder)
    for filename in os.listdir(knowledge_folder):
        filepath = os.path.join(knowledge_folder, filename)
        try:
            if filename.endswith('.txt'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    knowledge += f"\n\n--- {filename} ---\n"
                    knowledge += f.read()
            elif filename.endswith('.pdf'):
                doc = fitz.open(filepath)
                knowledge += f"\n\n--- {filename} ---\n"
                for page in doc:
                    knowledge += page.get_text()
            elif filename.endswith('.pptx'):
                prs = Presentation(filepath)
                knowledge += f"\n\n--- {filename} ---\n"
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if shape.has_text_frame:
                            for para in shape.text_frame.paragraphs:
                                knowledge += para.text + "\n"
            elif filename.endswith('.docx'):
                doc = Document(filepath)
                knowledge += f"\n\n--- {filename} ---\n"
                for para in doc.paragraphs:
                    knowledge += para.text + "\n"
        except Exception as e:
            print(f"Error reading {filename}: {e}")
    return knowledge

MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_memory(conversation):
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(conversation, f, ensure_ascii=False, indent=2)

knowledge = load_knowledge()

def build_conversation():
    base = [
        {
            "role": "system",
            "content": (
                "You are JARVIS, a professional offline AI assistant "
                "You are knowledgeable, concise, and formal in tone. "
                "You run entirely offline on local hardware for complete privacy. "
                "Answer clearly and helpfully like a professional assistant. "
                "Use the following knowledge base to answer questions:\n\n"
                + knowledge
            )
        }
    ]
    memory = load_memory()
    return base + memory
def pick_model(user_message, has_image=False):
    if has_image:
        return 'llava'
    code_keywords = ['code', 'python', 'function', 'debug', 'error', 'script',
                      'bug', 'compile', 'syntax', 'programming', 'class ', 'def ']
    if any(word in user_message.lower() for word in code_keywords):
        return 'qwen2.5-coder'
    return 'llama3.1:8b'

conversation = build_conversation()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    image_data = data.get('image', None)
    image_type = data.get('image_type', 'image/jpeg')
    pdf_text = data.get('pdf_text', None)

    if pdf_text:
        user_message = f"I uploaded a PDF. Here is its content:\n\n{pdf_text}\n\nQuestion: {user_message}"

    model = pick_model(user_message, has_image=bool(image_data))

    if image_data:
        conversation.append({
            'role': 'user',
            'content': user_message or "Describe this image in detail.",
            'images': [image_data]
        })
    else:
        conversation.append({'role': 'user', 'content': user_message})

    response = ollama.chat(model=model, messages=conversation)
    ai_reply = response['message']['content']
    conversation.append({'role': 'assistant', 'content': ai_reply})
    save_memory(conversation[1:])
    return jsonify({'reply': ai_reply, 'model_used': model})
@app.route('/clear', methods=['POST'])
def clear():
    global conversation
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    conversation = build_conversation()
    return jsonify({'status': 'cleared'})

@app.route('/reload', methods=['POST'])
def reload_knowledge():
    global knowledge, conversation
    knowledge = load_knowledge()
    conversation = build_conversation()
    return jsonify({'status': 'reloaded'})

@app.route('/extract_pdf', methods=['POST'])
def extract_pdf():
    file = request.files['file']
    doc = fitz.open(stream=file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return jsonify({'text': text})

if __name__ == '__main__':
    app.run(debug=True)