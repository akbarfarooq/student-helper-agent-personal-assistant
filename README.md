# Student Helper Agent

A LangChain v1 student assistant that uses Gemini, tools, short-term memory, and
structured output. It can answer questions about course timings, explain AI terms,
estimate study hours, ask quiz questions, remember a student's name, and create typed study plans.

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

3. Copy `.env.example` to `.env` and add a Gemini API key from
   [Google AI Studio](https://aistudio.google.com/apikey):

   ```env
   GOOGLE_API_KEY=your_real_api_key
   ```

4. Start the terminal agent:

   ```powershell
   python agent.py
   ```

   Or start the Chainlit browser UI:

   ```powershell
   chainlit run app.py -w
   ```

   Open the local URL printed by Chainlit, usually `http://localhost:8000`.

## Try It

- `Hi, I'm Ali. When is the LangChain class?`
- `What is an agent?`
- `I have 5 topics and 1.5 hours for each. What's the total?`
- `Quiz me about tools.`
- `What's my name?`
- `plan: Plan LangChain basics, 1 hour per topic`

Type `exit` or `quit` to end the chat. Conversation memory lasts until the program stops.
