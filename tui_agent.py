from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog
from agent import Agent


class TUIAgent(Agent, App):
    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+l", "clear", "Clear"),
    ]

    def __init__(self, session_id="tui"):
        Agent.__init__(self, session_id=session_id)
        App.__init__(self)

    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(id="chat")
        yield Input(placeholder="Ask something...")
        yield Footer()

    def on_mount(self):
        self.chat_box = self.query_one("#chat", RichLog)

    def on_input_submitted(self, event: Input.Submitted):
        question = event.value.strip()
        event.input.value = ""

        if not question:
            return

        self.chat_box.write(f"You: {question}")
        answer = self.chat(question)
        self.chat_box.write(f"Agent: {answer}")

    def action_clear(self):
        self.chat_box.clear()