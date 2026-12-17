# Student Help Agent

A basic interactive student study assistant built with LangChain and the Gemini
Developer API. It can answer study questions and use a small tool to report
today's date.

## Setup

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your Gemini API key from
   [Google AI Studio](https://aistudio.google.com/apikey):

   ```env
   GOOGLE_API_KEY=your_real_api_key
   ```

4. Start the agent:

   ```powershell
   python agent.py
   ```

Type `exit` or `quit` to end the chat. The conversation history is kept only
while the program is running.
