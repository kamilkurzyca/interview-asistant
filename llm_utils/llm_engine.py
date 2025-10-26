import logging
from typing import Optional, List
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnableWithMessageHistory

from llm_utils.prompts import Prompt

logger = logging.getLogger(__name__)

class Engine:
    def __init__(
        self,
        output_parser: JsonOutputParser,
        model_type: str = "google",
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.0,
        api_key: Optional[str] = None

    ):
        """
        Initialize the Engine with specified model and parameters.
        
        Args:
            output_parser (JsonOutputParser): Output parser for structured responses
            model_type (str): Type of model to use ('openai', 'anthropic', or 'google')
            model_name (str): The name of the model to use
            temperature (float): The temperature parameter for the model
            api_key (Optional[str]): API key for the model provider
        """
        self.model_type = model_type
        self.model_name = model_name
        self.temperature = temperature
        self.api_key = api_key
        self.parser = output_parser
        self.chain = None
        self.llm = self._initialize_model()
        self.message_history = ConversationBufferMemory()

    def _initialize_model(self) -> BaseChatModel:
        """
        Initialize the appropriate language model based on the model type.
        
        Returns:
            BaseChatModel: Initialized language model
        """
        model_kwargs = {
            "model": self.model_name,
            "temperature": self.temperature
        }
        
        if self.api_key:
            model_kwargs["api_key"] = self.api_key
            
        try:
            if self.model_type.lower() == "openai":
                return ChatOpenAI(**model_kwargs)
            elif self.model_type.lower() == "anthropic":
                return ChatAnthropic(**model_kwargs)
            elif self.model_type.lower() == "google":
                return ChatGoogleGenerativeAI(**model_kwargs)
            else:
                raise ValueError(f"Unsupported model type: {self.model_type}")
        except Exception as e:
            logger.error(f"Error initializing model: {str(e)}")
            raise

    def create_chain(self, prompt_template: PromptTemplate,memory: bool = False) -> None:
        """
        Create the LLM chain for classification.
        
        Args:
            memory (bool): If True, adds conversation memory to the chain
        
        This should be called before using the chain for classification.
        """
        prompt_template = self.prompt(self.parser)

        # Create base chain
        base_chain = prompt_template | self.llm | self.parser
        
        # Add memory if requested
        if memory:
            self.chain = RunnableWithMessageHistory(
                base_chain,
                lambda session_id: self.message_history,
                input_messages_key="text",
                history_messages_key="chat_history"
            )
            logger.info("Chain created successfully with memory enabled")
        else:
            self.chain = base_chain
            logger.info("Chain created successfully without memory")

    def get_chain(self) -> LLMChain:
        """
        Get the classification chain, creating it if it doesn't exist.
        
        Returns:
            LLMChain: The classification chain
        """
        if not self.chain:
            self.create_chain()
        return self.chain

    def clear_memory(self) -> None:
        """
        Clear the conversation history/memory.
        """
        self.message_history.clear()
        logger.info("Conversation memory cleared")

