import os
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

from tools.web import web_search, web_fetch
from tools.papers import paper_search, read_paper
from tools.files import read_file, write_file, list_files, edit_file

load_dotenv()


class Agent:
    def __init__(self, session_id="default"):
        self.session_id = session_id
        self.session_dir = ".agent/sessions"
        self.session_path = f"{self.session_dir}/{session_id}.json"
        os.makedirs(self.session_dir, exist_ok=True)

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY")
        )

        self.model = "openrouter/free"

        self.tool_map = {
            "web_search": web_search,
            "web_fetch": web_fetch,
            "paper_search": paper_search,
            "read_paper": read_paper,
            "read_file": read_file,
            "write_file": write_file,
            "list_files": list_files,
            "edit_file": edit_file,
        }

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web for a query.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"}
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "web_fetch",
                    "description": "Fetch content from a URL.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string"}
                        },
                        "required": ["url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "paper_search",
                    "description": "Search research papers using Hugging Face Papers.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"}
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_paper",
                    "description": "Read a paper using its arXiv or HF paper id.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "paper_id": {"type": "string"}
                        },
                        "required": ["paper_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_files",
                    "description": "List files in the workspace.",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read a file with line numbers.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {"type": "string"},
                            "start_line": {"type": "integer"},
                            "read_lines": {"type": "integer"}
                        },
                        "required": ["filename"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_file",
                    "description": "Write content to a file.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {"type": "string"},
                            "content": {"type": "string"}
                        },
                        "required": ["filename", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "edit_file",
                    "description": "Edit a file by replacing a line range.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "filename": {"type": "string"},
                            "start_line": {"type": "integer"},
                            "end_line": {"type": "integer"},
                            "new_text": {"type": "string"}
                        },
                        "required": ["filename", "start_line", "end_line", "new_text"]
                    }
                }
            }
        ]

        self.messages = []
        self.load_session()

    def load_session(self):
        if os.path.exists(self.session_path):
            try:
                with open(self.session_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.messages = data.get("messages", [])
            except json.JSONDecodeError:
                self.messages = []

    def save_session(self):
        data = {
        "id": self.session_id,
        "title": self.generate_title(),
        "timestamp": datetime.now().isoformat(),
        "messages":self.messages
        }

        with open(self.session_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def load_agents_md(self):
        if os.path.exists("AGENTS.md"):
            with open("AGENTS.md", "r", encoding="utf-8") as f:
                return f.read()
        return ""
    
    def list_sessions(self):
        if not os.path.exists(self.session_dir):
            return {"sessions": []}

        files = [
        f.replace(".json", "")
        for f in os.listdir(self.session_dir)
        if f.endswith(".json")
    ]

        return {"sessions": files}

    def dispatch(self, tool_name, args):
        if tool_name not in self.tool_map:
            return {"error": f"Unknown tool: {tool_name}"}

        return self.tool_map[tool_name](**args)


    def chat(self, user_input):
        return self.ask(user_input)


    def _run_loop(self):
        while True:
            user_input = input("You: ")

            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            print("Agent:", self.chat(user_input))

    def resume_session(self, session_id):
        self.session_id = session_id
        self.session_path = f"{self.session_dir}/{session_id}.json"
        self.load_session()
        return {"status": "resumed", "session_id": session_id}


    def generate_title(self):
        for msg in self.messages:
            if msg.get("role") == "user":
                text = msg.get("content", "")[:40]
                return text.replace(" ", "_").lower()
        return "untitled"

    def ask(self, user_input):

        if user_input.strip() == "/sessions":
            return self.list_sessions()

        if user_input.startswith("/resume "):
            session_id = user_input.replace("/resume ", "").strip()
            return self.resume_session(session_id)
        
        self.messages.append({"role": "user", "content": user_input})

        system_prompt = (
            "You are a Research Desk Agent. "
            "Use tools when needed for web, papers, and files. "
            "Do not ask the user to manually call tools. "
            + self.load_agents_md()
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *self.messages[-10:]
                ],
                tools=self.tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            if message.tool_calls:
                self.messages.append(message.model_dump())

                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments or "{}")

                    result = self.tool_map[tool_name](**args)

                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })

                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        *self.messages[-15:]
                    ]
                )

                answer = final_response.choices[0].message.content

            else:
                answer = message.content

        except Exception as e:
            answer = f"API Error: {str(e)}"

        self.messages.append({"role": "assistant", "content": answer})
        self.save_session()

        return answer