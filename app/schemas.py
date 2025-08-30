from pydantic import BaseModel, Field
from typing import List, Optional

class QueryRequest(BaseModel):
    """
    Schema for the query request.
    
    Attributes:
        query (str): The question or query to be processed.
    """
    query: str = Field(..., min_length=1, description="The question to be answered")

class QueryResponse(BaseModel):
    """
    Schema for the query response.
    
    Attributes:
        success (bool): Whether the request was successful
        message (str): Response message
        data (dict): Response data containing answer and source pages
    """
    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Response message")
    data: dict = Field(..., description="Response data containing answer and source pages")

class ErrorResponse(BaseModel):
    """
    Schema for error responses.
    
    Attributes:
        success (bool): Always False for error responses
        message (str): Error message
        data (dict): Empty dictionary for error responses
    """
    success: bool = Field(False, description="Always False for error responses")
    message: str = Field(..., description="Error message")
    data: dict = Field(default_factory=dict, description="Empty dictionary for error responses")
