from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from dotenv import load_dotenv
import google.generativeai as genai # Import the Google Generative AI library

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure the Google Gemini API with your API key
# The API key should be stored in your .env file as GEMINI_API_KEY
try:
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
    genai.configure(api_key=gemini_api_key)
    # Initialize the Gemini model
    # Changed model from 'gemini-pro' to 'gemini-1.5-flash' for broader compatibility
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    app.logger.error(f"Error configuring Gemini API: {str(e)}")
    # Handle the error, perhaps by not starting the app or disabling AI features
    gemini_model = None # Set model to None if configuration fails

@app.route('/')
def home():
    # This assumes you have an index.html file in your templates folder
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get("question")

    if not question:
        return jsonify({'answer': "Please ask a valid question."}), 400

    if gemini_model is None:
        return jsonify({'answer': "AI service is not configured. Please check server logs."}), 503

    try:
        # Use the Gemini model to generate content
        # For a simple question-answer, you can send the question directly
        response = gemini_model.generate_content(
            f"You are a helpful homework assistant. Answer the following question: {question}"
        )

        # Access the generated text from the response
        answer = response.text.strip()
        return jsonify({'answer': answer})

    except Exception as e:
        app.logger.error(f"Error in ask_question: {str(e)}")
        return jsonify({'answer': f"Error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
