from pydantic import BaseModel

class QuestionAndAnswer(BaseModel):
    """
    Represents an interview question with its answer and metadata.
    
    Attributes:
        question: The interview question text
        answer: The suggested answer to the question
        confidence: Confidence score for the answer (0.0 to 1.0)
        topic: The topic or category of the question
    """
    question: str
    answer: str
    confidence: float
    topic: str

class Question(BaseModel):
    """
    Represents an interview question.
    
    Attributes:
        question: The interview question text
    """
    question: str