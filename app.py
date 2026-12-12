"""SkidGPT: a small, dependency-free chatbot with local response rules."""

from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import operator
from pathlib import Path
import re


ROOT = Path(__file__).parent


def reply_to(message: str) -> str:
    """Answer common questions with a small set of predictable local rules."""
    text = message.strip()
    lower = text.lower()
    if not text:
        return "Type a message and I will do my best to help."
    if re.fullmatch(r"(hi|hello|hey|yo|good morning|good afternoon|good evening)[!. ]*", lower):
        return "Hey! I am SkidGPT. What can I help you with?"
    if re.search(r"\b(how are you|how is it going)\b", lower):
        return "I am doing well and ready to help. What are you working on?"
    if re.search(r"\b(your name|who are you|what are you|who made you)\b", lower):
        return "I am SkidGPT, your simple chat companion. I answer with basic local rules."
    if re.search(r"\b(bye|goodbye|see you)\b", lower):
        return "See you later! Come back whenever you want to chat."
    if re.search(r"\b(thank|thanks)\b", lower):
        return "You are welcome!"
    if re.search(r"\b(what can you do|what can you do for me|what all can you do|what can i ask you|what can you help me with|how can you help me|what are you capable of|what are your capabilities)\b", lower):
        return (
            "Here are a few things I can help with:\n\n"
            "• Answer greetings and tell a joke\n"
            "• Give the current date and time on this computer\n"
            "• Work out simple calculations and percentages\n"
            "• Explain basic Python, HTML, CSS, JavaScript, APIs, Git, and databases\n"
            "• Show simple Python examples, like functions and loops\n"
            "• Suggest first steps for debugging an error\n"
            "• Share a basic plan for starting a website\n\n"
            "I use local question-and-answer rules, so I only know a limited set of topics. I cannot browse the web or answer every open-ended question."
        )
    if re.search(r"\b(joke|make me laugh)\b", lower):
        return "Why did the computer get cold? It left its Windows open."

    percent = re.search(r"(-?\d+(?:\.\d+)?)\s*%\s*of\s*(-?\d+(?:\.\d+)?)", lower)
    if percent:
        value = float(percent.group(1)) * float(percent.group(2)) / 100
        return f"{percent.group(1)}% of {percent.group(2)} is {value:g}."
    calculation = re.search(r"(?:what is|calculate|compute|solve)?\s*(-?\d+(?:\.\d+)?)\s*([-+*/%]|\bplus\b|\bminus\b|\btimes\b|\bdivided by\b)\s*(-?\d+(?:\.\d+)?)", lower)
    if calculation:
        left = float(calculation.group(1))
        symbol = calculation.group(2)
        right = float(calculation.group(3))
        operations = {"+": operator.add, "plus": operator.add, "-": operator.sub, "minus": operator.sub,
                      "*": operator.mul, "times": operator.mul, "/": operator.truediv, "divided by": operator.truediv,
                      "%": operator.mod}
        try:
            result = operations[symbol](left, right)
            return f"{left:g} {symbol} {right:g} = {result:g}."
        except ZeroDivisionError:
            return "You cannot divide by zero."

    if re.search(r"\b(what is|explain)\s+(python|html|css|javascript|js)\b", lower):
        concepts = {
            "python": "Python is a general-purpose programming language known for readable syntax. It is used for automation, websites, data work, and many other tasks.",
            "html": "HTML describes the structure and content of a web page, such as headings, links, and forms.",
            "css": "CSS controls how a web page looks, including its colors, spacing, layout, and fonts.",
            "javascript": "JavaScript adds behavior to web pages, such as interactive buttons and live updates.",
            "js": "JavaScript adds behavior to web pages, such as interactive buttons and live updates.",
        }
        for name, answer in concepts.items():
            if re.search(rf"\b{re.escape(name)}\b", lower):
                return answer
    if re.search(r"\b(html|css|javascript|js)\b", lower) and re.search(r"\b(difference|compare|vs|versus)\b", lower):
        return "HTML gives a page its structure, CSS styles it, and JavaScript makes it interactive. They are often used together in a website."
    if re.search(r"\b(write|show|give|make|create)\b", lower) and re.search(r"\b(python|function)\b", lower) and re.search(r"\b(function|def)\b", lower):
        return "Here is a simple Python function:\n\n```python\ndef greet(name):\n    return f\"Hello, {name}!\"\n\nprint(greet(\"Sam\"))\n```"
    if re.search(r"\b(hello world|print hello)\b", lower) and re.search(r"\b(python|code|program)\b", lower):
        return "```python\nprint(\"Hello, world!\")\n```"
    if re.search(r"\b(for loop|loop)\b", lower) and re.search(r"\b(python|code|example)\b", lower):
        return "```python\nfor number in range(1, 6):\n    print(number)\n```\nThis prints the numbers 1 through 5."
    if re.search(r"\b(debug|debugging|error|traceback|bug)\b", lower):
        return "To debug it, read the last line of the error first, check the file and line number it names, then inspect the values used there. If you paste the error and the relevant code, I can help you reason through it."
    if re.search(r"\b(git|version control|commit|branch)\b", lower):
        return "Git tracks changes to files. Common commands are `git status` to inspect changes, `git add <file>` to stage a file, `git commit -m \"message\"` to save a snapshot, and `git log` to view commits."
    if re.search(r"\b(api|apis)\b", lower):
        return "An API is a defined way for programs to communicate. One program sends a request in an agreed format, and another returns a response."
    if re.search(r"\b(database|sql|table|query)\b", lower):
        return "A database stores and organizes information. In a relational database, data is kept in tables; SQL is commonly used to query and update those tables."
    if re.search(r"\b(website|web page|webpage)\b", lower) and re.search(r"\b(build|make|start|create)\b", lower):
        return "A simple website can start with an HTML file for content, a CSS file for styling, and JavaScript for interactions. Python can serve those files and handle form submissions."
    if re.search(r"\b(time|date|today)\b", lower):
        now = datetime.now().astimezone()
        return f"It is {now.strftime('%A, %B %d, %Y at %I:%M %p')} on this computer."
    if re.search(r"\b(python|programming|code|developer|coding)\b", lower):
        return "I can offer basic coding examples and explanations. Share the language, goal, and any error message, and I will try a local response."
    return "I do not know that one yet. I use basic local replies, so try asking a simple question."


class SkidGPTHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        page = (ROOT / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(size))
            message = data.get("message", "")
            if not isinstance(message, str):
                raise ValueError("message must be text")
            body = json.dumps({"reply": reply_to(message[:4000])}).encode("utf-8")
            self.send_response(200)
        except (ValueError, json.JSONDecodeError):
            body = json.dumps({"error": "Please send a valid text message."}).encode("utf-8")
            self.send_response(400)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8001), SkidGPTHandler)
    print("SkidGPT is running at http://127.0.0.1:8001")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSkidGPT server stopped.")
    finally:
        server.server_close()
