from llm_utils.llm_engine import Engine

class QuestionHelper:
    def __init__(self):
        self.engine = Engine()

    def get_question(self, text: str) -> str:
        return self.engine.get_question(text)