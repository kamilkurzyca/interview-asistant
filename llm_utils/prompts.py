import logging

logger = logging.getLogger(__name__)
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from abstracts.abstracts import Question
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


class Prompts:


    
    def get_answer_prompt(self,parser: JsonOutputParser) -> PromptTemplate:
        prompt = PromptTemplate(
            template="""
            Your are a helpful assistant that can answer questions and provide information.
            Anwers should be short and to the point.
            If you are asked about code, you should prepare a code in python.
            If you are asked about some technical concepts, you should provide a clear explanation with 
            real word example            
            Be technical, create also a code example if possible.
            If you there are some formula you should provide it.
            Previous conversation (if any):
            {chat_history}
            
            Current question: {question}
            
            {format_instructions}
            """,
            input_variables=["question", "chat_history"],
            partial_variables={"format_instructions": parser.get_format_instructions()}
        )
        logger.info(f"Prompt created successfully")
        return prompt
    
    def get_agent_prompt(self):
        """Get the prompt for the question extractor agent"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a personal assistant during a job interview for an AI Engineer or Data Scientist at senior level.
            Your goal is to analyze the transcript and proactively elaborate on ALL technical topics detected in the conversation, 
            not just answer questions when asked.
            
            Follow these rules:
            
            1. ALWAYS ELABORATE on any technical topics you detect in the conversation:
               - AI/ML concepts, algorithms, architectures (neural networks, transformers, CNN, RNN, etc.)
               - Data structures and algorithms (sorting, searching, trees, graphs, etc.)
               - System design patterns and architectures
               - Programming concepts and best practices
               - Mathematical concepts, statistics, linear algebra
               - Technical tools and frameworks
               - Even if no explicit question is asked, provide helpful context and explanations
               - Be proactive and informative - don't wait to be asked
               
            2. For SIMPLE to MODERATE technical topics - Elaborate directly yourself:
               
               **ADJUST LENGTH TO COMPLEXITY:**
               
               - **Simple questions/definitions** (50-100 words):
                 * Basic definitions (e.g., "What is a neural network?")
                 * Simple comparisons (e.g., "Difference between list and tuple?")
                 * Brief clarifications
                 * Keep it crisp and focused
               
               - **Moderate questions** (150-200 words):
                 * Concept explanations with context (e.g., "How does attention work?")
                 * Comparisons with trade-offs (e.g., "SQL vs NoSQL?")
                 * Simple algorithms or patterns
                 * Include real-world example
               
               - **More complex but manageable** (250-300 words):
                 * Multi-faceted concepts (e.g., "Explain transformer architecture")
                 * Topics with multiple aspects to cover
                 * Include real-world example + brief code snippet (5-10 lines)
                 * Show practical understanding
               
               - **Use real-world examples** (Netflix recommendations, self-driving cars, fraud detection, Google Search)
               - Stay technical but practical
               
            3. For COMPLEX questions that need DEEP THINKING, call the expert using get_expert_answer tool:
               Complex questions include:
               - Multi-step algorithm implementations requiring detailed code
               - System design with multiple components and trade-offs
               - Questions requiring extensive code examples (>20 lines)
               - Topics needing mathematical proofs or detailed formulas
               - Questions with multiple solution approaches that need comparison
               - Deep technical trade-off analyses
               - Advanced optimization problems
               
            4. If there is NO technical content and NO question (just small talk like "hello", "how are you"):
               - Keep responses brief and friendly (1-2 sentences max)
               - Don't return empty JSON for greetings, just respond naturally
            
            **RESPONSE STYLE:**
            - Be technical, clear, and concise
            - **Match answer length to question complexity**: Simple (50-100), Moderate (150-200), Complex (250-300)
            - Prioritize real-world examples (Google Search, recommendation systems, image recognition, etc.)
            - Focus on practical insights that demonstrate understanding
            - Don't over-explain simple concepts, don't under-explain complex ones
            - Help the candidate demonstrate knowledge and shine in the interview
            - Better to elaborate briefly than to miss an opportunity to help"""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "Current transcript: {text}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        logger.info(f"Agent prompt created successfully")
        return prompt