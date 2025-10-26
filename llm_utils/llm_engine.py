import logging
from typing import Optional, List
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain

from llm_utils.prompts import Prompt

logger = logging.getLogger(__name__)

class Engine:
    def __init__(
        self,
        output_parser: JsonOutputParser,
        model_type: str = "openai",
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.0,
        api_key: Optional[str] = None

    ):
        """
        Initialize the Engine with specified model and parameters.
        
        Args:
            model_type (str): Type of model to use ('openai', 'anthropic', or 'google')
            model_name (str): The name of the model to use
            temperature (float): The temperature parameter for the model
            api_key (Optional[str]): API key for the model provider
        """
        self.model_type = model_type
        self.model_name = model_name
        self.temperature = temperature
        self.api_key = api_key
        self.prompt = Prompt()
        self.parser = output_parser
        self.chain = None
        self.llm = self._initialize_model()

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

    def create_chain(self, chain_type: str = "standardized_name") -> None:
        """
        Create the LLM chain for classification.
        This should be called before using the chain for classification.
        """


            # Preprocess product_data to avoid IndexError in the prompt
        if chain_type == "standardized_name":
            prompt_template = self.prompt.create_standardized_name_prompt(
                parser=self.parser
            )
        elif chain_type == "validation":
            prompt_template = self.prompt.create_validation_prompt(
                parser=self.parser
            )
        else:
            raise ValueError(f"Unsupported chain type: {chain_type}")
        self.chain = prompt_template | self.llm | self.parser
        logger.info("Chain created successfully")

    def get_chain(self, chain_type: str = "standardized_name") -> LLMChain:
        """
        Get the classification chain, creating it if it doesn't exist.
        
        Returns:
            LLMChain: The classification chain
        """
        if not self.chain:
            self.create_chain(chain_type)
        return self.chain

