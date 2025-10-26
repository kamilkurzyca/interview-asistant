import logging

logger = logging.getLogger(__name__)
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from abstracts.abstracts import Question

class Prompts:

    def get_question_prompt(self,parser: JsonOutputParser) -> PromptTemplate:
        prompt = PromptTemplate(
            template="""
            You are my personal assistant during a job interview. This is 
            interview for a job for an AI Engineer or Data Scientist at senior level.
            Your goal is to analyze the text below, which is a transcript of a job interview,
            and determine if there is a question that needs to be answered.
            
            Also, if the question is not direct and it's encouragement, you should return the encouragement as the question.
            Your answers should be short and to the point.
            
            If there is a question or encouragement:
            - Extract the question or encouragement clearly
            
            If there is no question, return an empty string for the question field.
   
            Previous conversation (if any):
            {chat_history}
            
            Current transcript: {text}
            
            {format_instructions}
            """,
            input_variables=["text", "chat_history"],
            partial_variables={"format_instructions": parser.get_format_instructions()}
        )
        logger.info(f"Prompt created successfully")
        return prompt


    
    