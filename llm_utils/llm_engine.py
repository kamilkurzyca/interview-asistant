import logging
from typing import Optional, List, Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnableWithMessageHistory, RunnableLambda
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage

logger = logging.getLogger(__name__)

class Engine:
    def __init__(
        self,
        model_type: str = "google",
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.0,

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
        self.chain = None
        self.llm = self._initialize_model()
        self.message_history = InMemoryChatMessageHistory()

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

    def create_chain(self, prompt_template: PromptTemplate,parser: JsonOutputParser,memory: bool = False) -> None:
        """
        Create the LLM chain for classification.
        
        Args:
            memory (bool): If True, adds conversation memory to the chain
        
        This should be called before using the chain for classification.
        """
        prompt=prompt_template(parser)

        # Create base chain
        base_chain = prompt | self.llm | parser
        
        # Add memory if requested
        if memory:
            # Create a wrapper that adds conversation history to the prompt
            def chain_with_history(inputs: Dict[str, Any]) -> Dict[str, Any]:
                """Wrapper that injects conversation history into the chain."""
                # Get chat history messages
                history_messages = self.message_history.messages
                
                # Format history as text
                chat_history = ""
                if history_messages:
                    for msg in history_messages:
                        if isinstance(msg, HumanMessage):
                            chat_history += f"Human: {msg.content}\n"
                        elif isinstance(msg, AIMessage):
                            chat_history += f"Assistant: {msg.content}\n"
                
                # Add history to the input
                inputs_with_history = inputs.copy()
                inputs_with_history["chat_history"] = chat_history
                
                # Run the chain
                result = base_chain.invoke(inputs_with_history)
                
                # Save to history - get the first non-chat_history key as the input content
                input_content = None
                for key, value in inputs.items():
                    if key != "chat_history":
                        input_content = value
                        break
                
                if input_content:
                    self.message_history.add_message(HumanMessage(content=str(input_content)))
                    self.message_history.add_message(AIMessage(content=str(result)))
                
                return result
            
            self.chain = RunnableLambda(chain_with_history)
            logger.info("Chain created successfully with memory enabled")
        else:
            # Create wrapper that adds empty chat_history for non-memory chains
            def chain_without_history(inputs: Dict[str, Any]) -> Dict[str, Any]:
                """Wrapper that adds empty chat history."""
                inputs_with_history = inputs.copy()
                inputs_with_history["chat_history"] = ""
                return base_chain.invoke(inputs_with_history)
            
            self.chain = RunnableLambda(chain_without_history)
            logger.info("Chain created successfully without memory")

    def get_chain(self) -> LLMChain:
        """
        Get the classification chain, creating it if it doesn't exist.
        
        Returns:
            LLMChain: The classification chain
        """
        if not self.chain:
            self.create_chain()
            logger.info("Chain created successfully")
        else:
            logger.info("Chain already created")
        return self.chain

    def clear_memory(self) -> None:
        """
        Clear the conversation history/memory.
        """
        self.message_history.clear()
        logger.info("Conversation memory cleared")

