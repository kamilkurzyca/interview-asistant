from llm_utils.llm_engine import Engine
from llm_utils.prompts import Prompts
from langchain_core.output_parsers import JsonOutputParser
from abstracts.abstracts import QuestionAndAnswer

class AIExpert:
    def __init__(self):
        self.engine = Engine(model_type="google",model_name="gemini-2.5-pro")
        self.prompts = Prompts()
        self.chain = self.create_chain()

    def create_chain(self) -> None:
        prompt_template = self.prompts.get_answer_prompt
        parser=JsonOutputParser(pydantic_object=QuestionAndAnswer)
        self.engine.create_chain(prompt_template,parser,memory=True) 
        return self.engine.get_chain()
    
    def get_answer(self, question: str) -> dict:
        return self.chain.invoke({"question": question})