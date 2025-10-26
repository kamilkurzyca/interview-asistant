from llm_utils.llm_engine import Engine
from llm_utils.prompts import Prompts
from llm_utils.ai_expert import AIExpert
from langchain_core.tools import tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage

class QuestionExtractor:

    def __init__(self):
        self.engine = Engine()
        self.prompts = Prompts()
        self.ai_expert = AIExpert()
        self.tools = self._create_tools()
        self.message_history = InMemoryChatMessageHistory()
        self.agent_executor = self.create_agent()

    def _create_tools(self):
        """Create tools that the agent can use"""
        @tool
        def get_expert_answer(question: str) -> dict:
            """Call this tool when you detect a question that needs to be answered. 
            This tool will provide an expert answer to the question.
            
            Args:
                question: The question text that needs to be answered
                
            Returns:
                A dictionary with the question, answer, confidence, and topic
            """
            return self.ai_expert.get_answer(question)
        
        return [get_expert_answer]

    def create_agent(self):
        """Create an agent with tool calling capabilities"""
        # Get prompt from prompts module
        prompt = self.prompts.get_agent_prompt()
        
        # Create agent with tools
        agent = create_tool_calling_agent(self.engine.llm, self.tools, prompt)
        
        # Create executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3,
            return_intermediate_steps=True
        )
        
        return agent_executor

    def get_question(self, text: str) -> dict:
        """Process the text and get answer if there's a question"""
        # Get chat history messages
        chat_history = self.message_history.messages
        
        # Invoke the agent with current text and chat history
        result = self.agent_executor.invoke({
            "text": text,
            "chat_history": chat_history
        })
        
        # Check if the agent used any tools (intermediate_steps)
        intermediate_steps = result.get("intermediate_steps", [])
        
        # Determine the response
        response = None
        if intermediate_steps:
            # Get the last tool call result (should be the expert answer)
            for action, tool_output in intermediate_steps:
                if action.tool == "get_expert_answer" and isinstance(tool_output, dict):
                    response = tool_output
                    break
        
        if response is None:
            # Fallback to the agent's output
            output = result.get("output", {})
            
            # If output is a dict, use it directly
            if isinstance(output, dict):
                response = output
            else:
                # If output is a string, wrap it
                response = {"message": output} if output else {}
        
        # Save conversation to history
        self.message_history.add_message(HumanMessage(content=text))
        
        # Format the response for history
        if isinstance(response, dict):
            if "answer" in response:
                # Expert answer format
                history_content = f"Question: {response.get('question', '')}\nAnswer: {response.get('answer', '')}"
            elif "message" in response:
                history_content = response.get("message", "")
            else:
                history_content = str(response)
        else:
            history_content = str(response)
        
        self.message_history.add_message(AIMessage(content=history_content))
        
        return response

    def clear_memory(self) -> None:
        """Clear the conversation history/memory."""
        self.message_history.clear()


