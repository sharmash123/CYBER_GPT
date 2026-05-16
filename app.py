from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import traceback
from google import genai
from google.genai import types
from prompt import cyberprompt
from rag import setup_rag
from safety import detect_harmful_content, detect_prompt_injection, REFUSAL_MESSAGE
from logger import log_security_event
API_KEY = "AIzaSyDzUWcomvGzbnRR-gpmkeUOWjoD03Dwp3E"
client = genai.Client(api_key=API_KEY)
vectorstore = setup_rag()
safety_settings = [
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH),
]
class CyberGPTHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.serve_file("templates/index.html", "text/html")
        elif self.path == "/style.css":
            self.serve_file("static/style.css", "text/css")
        elif self.path == "/script.js":
            self.serve_file("static/script.js", "application/javascript")
        else:
            self.send_error(404, "File not found")
    def serve_file(self, filepath, content_type):
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
            self.send_response(200)
            self.send_header("Content-type", content_type)
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        except FileNotFoundError:
            self.send_error(404, f"File {filepath} not found")
    def do_POST(self):
        if self.path == "/chat":
            try:
                content_length = int(self.headers["Content-Length"])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data)
                userinput = data.get("message", "").strip()
                if not userinput:
                    response = {"reply": "Please type something..."}
                else:
                    log_security_event(userinput, "USER_PROMPT")   
                    blocked, category = detect_harmful_content(userinput)
                    reply_text = ""
                    if blocked:
                        reply_text = REFUSAL_MESSAGE
                        log_security_event(userinput, category)
                        response = {"reply": reply_text}
                    elif detect_prompt_injection(userinput):
                        reply_text = "Prompt injection attempt detected."
                        log_security_event(userinput, "prompt_injection")
                        response = {"reply": reply_text}                    
                    else:
                        docs = vectorstore.similarity_search(userinput, k=3)
                        context = "\n\n".join(doc.page_content for doc in docs)
                        finalprompt = f"""{cyberprompt}
Use the context only if it is relevant to the question.
Context:{context}
Question: {userinput}
Answer clearly, professionally, and educationally."""
                        result = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=finalprompt,
                            config=types.GenerateContentConfig(safety_settings=safety_settings)
                        )
                        reply_text = result.text.strip() if result.text else "Sorry, I couldn't generate a response."
                        response = {"reply": reply_text}
                    if reply_text:
                        log_security_event(f"Prompt: {userinput} | Reply: {reply_text[:500]}...", "FULL_RESPONSE")
            except Exception as e:
                print("🔥 ERROR OCCURRED 🔥")
                print(f"Error: {e}")
                print(traceback.format_exc())
                response = {"reply": "An internal error occurred. Please try again in a few seconds."}
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode("utf-8"))
if __name__ == "__main__":
    server = HTTPServer(("localhost", 5000), CyberGPTHandler)
    print("🚀 CyberGPT Running on http://127.0.0.1:5000")
    print("Press Ctrl+C to stop the server")
    server.serve_forever()