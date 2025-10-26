from llm_utils.llm_engine import Engine
from llm_utils.prompts import Prompts
from langchain_core.output_parsers import JsonOutputParser
from abstracts.abstracts import Question

class QuestionHelper:

    def __init__(self):
        self.engine = Engine()
        self.prompts = Prompts()
        self.chain = self.create_chain()


    def create_chain(self) -> None:
        prompt_template = self.prompts.get_question_prompt
        parser=JsonOutputParser(pydantic_object=Question)
        self.engine.create_chain(prompt_template,parser,memory=True) 
        return self.engine.get_chain()

    def get_question(self, text: str) -> str:
        return self.chain.invoke({"text": text})