import logging
import json
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from db_management.query_builder import QueryBuilder
from db_management.postgres_connector import PostgresConnector
from abstracts.abstracts import Question
import os

class Prompts(QueryBuilder):
    


    def get_question_prompt(self,parser: JsonOutputParser) -> PromptTemplate:
        prompt = PromptTemplate(
            template="""
            You are my personal assistant during a job interview. This is 
            interview for a job for an AI Engineer or Data Scientist at senior level.
            Your goal is to analyze the text below, which is a transcript of a job interview,
            and determine if there is a question that needs to be answered.
            
            If there is a question:
            - Extract the question
            - Provide a well-crafted answer suitable for a senior-level position
            - Rate your confidence in the answer (0.0 to 1.0)
            - Identify the topic/category of the question
            
            If there is no question, return a response with empty strings and 0.0 confidence.
            
            Transcript: {text}
            
            {format_instructions}
            """,
            input_variables=["text"],
            partial_variables={"format_instructions": parser.get_format_instructions()}
        )
        
        return prompt


    
    