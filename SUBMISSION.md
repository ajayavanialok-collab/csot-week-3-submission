# Week 4 Submission – Research Desk Agent

## Overview

For Week 4, I built a Research Desk Agent by extending the chatbot developed in the previous weeks. Instead of being just a conversational chatbot, the agent can now perform different tasks using built-in tools such as web search, paper search, and file operations. The project also supports saving conversations so that a previous session can be resumed later.

The goal of this assignment was to understand how AI agents are structured and how different tools can be connected with a language model to make it more useful.

---

## Features

- Terminal-based REPL agent.
- Full-screen TUI agent using Textual.
- Common Agent base class shared by both interfaces.
- Session persistence using JSON files.
- Tool registry and dispatch system.
- Web search tool.
- Web page fetch tool.
- arXiv paper search.
- File reading and writing tools.
- File editing and listing tools.
- Multi-turn conversation support.
- Resume previous sessions using a session ID.

---

## Project Structure

```
week4/
│
├── agent.py
├── repl_agent.py
├── tui_agent.py
├── main.py
├── requirements.txt
├── SUBMISSION.md
│
├── tools/
│   ├── __init__.py
│   ├── web.py
│   ├── papers.py
│   └── files.py
│
└── .agent/
    └── sessions/
```

---

## Agent Architecture

The project follows a simple class hierarchy.

### Agent

The `Agent` class contains the common logic used by every interface. It is responsible for:

- Managing conversation history.
- Calling the language model.
- Registering available tools.
- Dispatching tool requests.
- Saving and loading sessions.

This keeps all the core functionality in one place.

### REPLAgent

`REPLAgent` inherits from the `Agent` class and provides a command-line interface where the user can interact with the agent through the terminal.

### TUIAgent

`TUIAgent` also uses the base `Agent` class but provides a full-screen Textual interface. Since both interfaces share the same backend logic, there is very little duplicated code.

---

## Session Persistence

One of the main additions in this assignment is session persistence.

Every conversation is automatically saved inside:

```
.agent/sessions/
```

Each session is stored as a JSON file containing:

- Session ID
- Timestamp
- Conversation history

This allows the user to continue a previous conversation by providing the same session ID.

Example:

```
python main.py --mode repl --session demo
```

Running the same command again resumes the previous conversation.

---

## Tool Registry

Instead of writing separate logic for every tool, I created a tool registry using a dictionary.

Each tool name is mapped to its corresponding function.

Example tools include:

- web_search
- web_fetch
- paper_search
- read_paper
- read_file
- write_file
- edit_file
- list_files

Whenever the user enters a tool command, the agent identifies the tool and calls the appropriate function automatically.

This approach makes it easy to add more tools in the future.

---

## How the Agent Works

The overall workflow is:

1. The user enters a query.
2. The agent checks whether it is a tool command.
3. If it is a tool command, the corresponding tool is executed.
4. Otherwise, the request is sent to the language model.
5. The response is displayed to the user.
6. The complete conversation is saved in the current session.

---

## File Tools

The project supports several file operations.

### Read File

Reads the contents of a file.

### Write File

Creates a new file or overwrites an existing one.

### Edit File

Updates specific text inside an existing file.

### List Files

Displays all available files inside the workspace directory.

To avoid modifying random files on the computer, all file operations are restricted to the project workspace.

---

## Paper Tools

The project includes basic support for searching research papers.

The paper search tool queries arXiv and returns matching research papers based on the user's search query.

A placeholder paper reading tool has also been included for future improvements.

---

## Web Tools

Two web-related tools are available.

### Web Search

Performs a basic web search.

### Web Fetch

Downloads the contents of a web page for further processing.

---

## Design Decisions

One design decision I made was to separate the tools into different files instead of keeping everything inside the main agent. This makes the code easier to understand and allows new tools to be added without changing the core agent.

Another decision was to use a common base `Agent` class. Both the REPL and TUI interfaces reuse the same backend logic, reducing duplicate code.

For file handling, I restricted all operations to a workspace folder so that the agent cannot accidentally modify files outside the project directory.

---

## Challenges Faced

While working on this assignment, I faced several issues:

- Understanding how to organise the project into multiple files.
- Implementing session saving and loading.
- Managing different tools using a registry.
- Handling API errors from OpenRouter.
- Working with the Textual library for the TUI interface.

These issues helped me understand how AI agents are structured and how different components communicate with each other.

---

## Specific Bug I Fixed

One bug I faced was that OpenAI tool-call messages could not be directly saved in JSON because they were `ChatCompletionMessage` objects. This broke session saving with a JSON serialization error. I fixed it by converting tool-call messages into normal dictionaries using `model_dump()` before saving them.

## Tool Dispatch Loop

The agent first sends the user query to the model with available tool schemas. If the model decides that a tool is needed, the agent reads the tool name and arguments, sends them to the `dispatch()` method, executes the correct function from `tool_map`, appends the tool result back into the conversation, and then asks the model for the final answer.

## Why HF Papers

I used Hugging Face Papers because it gives structured paper results with IDs, titles, summaries, and URLs. For reading papers, I also added an arXiv fallback so normal arXiv links like `https://arxiv.org/abs/...` still work.

## Learning Outcomes

Through this assignment, I learned:

- How AI agents are organised internally.
- How inheritance helps reduce duplicate code.
- How tool dispatch works.
- How session persistence can be implemented using JSON.
- How to separate project components into different modules.
- How REPL and TUI interfaces can share the same backend logic.

---

## Setup Instructions

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Add API Key

Create a `.env` file:

```env
OPENROUTER_API_KEY=your_api_key_here
```

---

## Running the Project

### REPL Mode

```bash
python main.py --mode repl
```

### Resume Previous Session

```bash
python main.py --mode repl --session demo
```

### TUI Mode

```bash
python main.py --mode tui
```

---

## Example Tool Commands

```
/web_search artificial intelligence

/web_fetch https://example.com

/paper_search transformers

/list_files

/write_file notes.txt | This is my first note.

/read_file notes.txt

/edit_file notes.txt | first | updated
```

---

## Conclusion

This assignment helped me move beyond a simple chatbot and understand how an AI agent is designed. By combining different tools, session management, and multiple user interfaces, I gained practical experience in building a modular and reusable agent architecture. The project also gave me a better understanding of how language models can be integrated with external tools to perform tasks beyond normal conversation.