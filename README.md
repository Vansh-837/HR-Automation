# HR Policy Q&A Assistant

A FastAPI-based chatbot that answers questions about your HR policy PDF using Retrieval-Augmented Generation (RAG) with Google's Gemini model and ChromaDB for semantic search. The assistant loads your HR policy, splits it into chunks, embeds and stores them, and uses Gemini to generate answers with page references.

---

## Features
- Query your HR policy PDF through a REST API
- Uses ChromaDB for fast semantic retrieval
- Google's Gemini model for accurate, context-aware answers
- FastAPI backend with proper error handling
- Caches embeddings for fast repeated queries

## Project Structure
- `app/main.py`: FastAPI app, main entry point
- `app/routes.py`: API endpoints and request handling
- `app/schemas.py`: Pydantic models for request/response validation
- `app/utils/`:
  - `loader.py`: Loads and splits PDF files
  - `retriever.py`: Handles ChromaDB storage and retrieval
  - `generator.py`: Gemini model-based answer generation
  - `config.py`: Application configuration and settings
- `data/HRpolicy.pdf`: HR policy document
- `requirements.txt`: Project dependencies

## Installation
```bash
# Clone the repo and cd into it
git clone <repo-url>
cd hr-assistant-bot

# Create and activate virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies using requirements.txt
pip install -r requirements.txt
```

## Environment Setup
Create a `.env` file in the root directory with:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

## HR Document Setup
**Important**: To test the system with your company's HR documents:

1. Replace the existing `data/HRpolicy.pdf` with your company's HR policy document
2. Ensure the document is in PDF format 
3. Name it `HRpolicy.pdf` or update the path in `app/routes.py` (line 26) accordingly
4. The system will automatically process and index your document when you make your first query

Example HR documents you can test with:
- Employee handbook
- Leave policies  
- Compensation and benefits guide
- Code of conduct
- Remote work policies

## Usage
```bash
# Start the FastAPI server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints
- POST `/ask`: Ask questions about the HR policy
  ```json
  {
    "query": "What are the office timings?"
  }
  ```
  
  Headers required:
  ```
  Content-Type: application/json
  ```

Example using curl:
```bash
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"query": "What are the office timings?"}'
```

Example using Postman:
1. Set request type to POST
2. Enter URL: `http://localhost:8000/ask`
3. In Headers tab:
   - Add `Content-Type: application/json`
4. In Body tab:
   - Select "raw"
   - Select "JSON" from the dropdown
   - Enter:
     ```json
     {
         "query": "What are the office timings?"
     }
     ```

## Requirements
- Python 3.10.16
- Google Gemini API key
- Your company's HR policy document (replace `data/HRpolicy.pdf`)

## Testing with Your Company's HR Documents
1. **Backup the original**: Save the existing `data/HRpolicy.pdf` if needed
2. **Add your HR document**: Place your company's HR policy PDF in the `data/` folder 
3. **Rename appropriately**: Either name it `HRpolicy.pdf` or update the filename reference in `app/routes.py`
4. **Test queries**: Start with simple questions like:
   - "What are the office hours?"
   - "What is the leave policy?" 
   - "How do I request time off?"
   - "What are the employee benefits?"

The system will automatically process and index your document on the first query.

## API Response Format
```json
{
  "success": true,
  "message": "Successfully processed query.",
  "data": {
    "answer": "The answer to your question...",
    "source_page": "2"
  }
}
```

## Customization
- Replace `data/HRpolicy.pdf` with your own policy document
- Adjust chunk size and overlap in `config.py`
- Modify the prompt template in `generator.py`

## Support
For issues, open a ticket or contact the maintainer.

## License
[Add your license here]
