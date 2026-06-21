from agent import Agent


class REPLAgent(Agent):
    def run(self):
        print("Research Desk Agent Started")
        print("Type exit to stop\n")
        self._run_loop()