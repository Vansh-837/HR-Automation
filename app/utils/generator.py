from app.utils.config import MODEL_NAME
import google.generativeai as genai
from typing import Dict, Any, Optional
import json
import logging

logger = logging.getLogger(__name__)

class GeminiGenerator:
    """
    A class for generating answers using Google's Gemini model.
    
    Attributes:
        model: Gemini model instance
    """
    
    def __init__(self, model_name: str = MODEL_NAME):
        """
        Initialize the GeminiGenerator.
        
        Args:
            model_name (str): Name of the Gemini model to use
        """
        try:
            self.model = genai.GenerativeModel(model_name)
            logger.info(f"Initialized Gemini model: {model_name}")
        except Exception as e:
            logger.error(f"Error initializing Gemini model: {str(e)}")
            raise
    
    def _create_prompt(self, context: str, query: str) -> str:
        """
        Create the prompt for the model.
        
        Args:
            context (str): Context information
            query (str): User's query
            
        Returns:
            str: Formatted prompt
        """
        return f"""Use the following context to answer the user's query. 
Provide concise answers when possible and stick strictly to the information in the document. Be leniant with the speelling in the query, 
and give the closest possible answer to that term. whenever no answer is found, say exactly ""I'm sorry, I wasn't able to generate a suitable response. Could you please try rephrasing your question?"

Context:
{context}

User's Query:
{query}

Expected Output Format (JSON):
{{
    "status": true/false,
    "message": "Message indicating success or failure",
    "data": {{
        "answer": "The extracted answer",
        "pages": ["page_number_1", "page_number_2", ...]
    }}
}}

Answer:"""
    
    def _validate_response(self, response: Dict[str, Any]) -> bool:
        """
        Validate the model's response format.
        
        Args:
            response (Dict[str, Any]): Response to validate
            
        Returns:
            bool: True if response is valid, False otherwise
        """
        required_keys = ["status", "message", "data"]
        data_keys = ["answer", "pages"]
        
        try:
            # Check top-level keys
            if not all(key in response for key in required_keys):
                logger.error("Missing required keys in response")
                return False
            
            # Check data keys
            if not all(key in response["data"] for key in data_keys):
                logger.error("Missing required keys in data")
                return False
            
            # Validate types
            if not isinstance(response["status"], bool):
                logger.error("Status must be boolean")
                return False
            
            if not isinstance(response["message"], str):
                logger.error("Message must be string")
                return False
            
            if not isinstance(response["data"]["answer"], str):
                logger.error("Answer must be string")
                return False
            
            if not isinstance(response["data"]["pages"], list):
                logger.error("Pages must be list")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating response: {str(e)}")
            return False
    
    def generate(self, context: str, query: str) -> str:
        """
        Generate an answer using the Gemini model.
        
        Args:
            context (str): Context information
            query (str): User's query
            
        Returns:
            str: Generated answer in JSON format
            
        Raises:
            ValueError: If context or query is empty
            RuntimeError: If model generation fails
        """
        if not context.strip() or not query.strip():
            raise ValueError("Context and query cannot be empty")
        
        try:
            prompt = self._create_prompt(context, query)
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Try to parse the response as JSON
            try:
                # First, try to clean up the response text if it contains markdown code blocks
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                response_json = json.loads(response_text)
                
                # If the response is nested, extract the inner response
                if "data" in response_json and isinstance(response_json["data"], dict) and "answer" in response_json["data"]:
                    if isinstance(response_json["data"]["answer"], str) and response_json["data"]["answer"].startswith("```json"):
                        # Handle nested JSON in the answer field
                        nested_json = response_json["data"]["answer"].split("```json")[1].split("```")[0].strip()
                        response_json = json.loads(nested_json)
                
                if not self._validate_response(response_json):
                    logger.warning("Invalid response format from model")
                    # Return a formatted error response
                    return json.dumps({
                        "success": False,
                        "message": "Invalid response format from model",
                        "data": {
                            "answer": "I'm sorry, I wasn't able to generate a suitable response. Could you please try rephrasing your question?",
                            "source_page": None
                        }
                    })
                
                # Format the response in the desired structure
                return json.dumps({
                    "success": response_json["status"],
                    "message": response_json["message"],
                    "data": {
                        "answer": response_json["data"]["answer"],
                        "source_page": response_json["data"]["pages"][0] if response_json["data"]["pages"] else None
                    }
                })
                
            except json.JSONDecodeError:
                logger.error("Failed to parse model response as JSON")
                # Try to extract a meaningful response from the text
                return json.dumps({
                    "success": True,
                    "message": "Successfully generated response",
                    "data": {
                        "answer": response_text,
                        "source_page": None
                    }
                })
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return json.dumps({
                "success": False,
                "message": f"Failed to generate response: {str(e)}",
                "data": {
                    "answer": "I apologize, but I encountered an error while processing your request. Please try again later.",
                    "source_page": None
                }
            })
