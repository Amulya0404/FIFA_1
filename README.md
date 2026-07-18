# StadiumGenAI for FIFA World Cup 2026

A Python-based GenAI-enabled stadium operations prototype that enhances navigation, crowd management, accessibility, volunteer support, and operational intelligence.

## Features

- Fan navigation guidance with multilingual output
- Crowd safety and venue operations recommendations
- Accessibility and transportation planning
- Volunteer/staff support guidance
- Real-time GenAI responses when `OPENAI_API_KEY` is configured

## Setup

1. Open a terminal in this folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Set your OpenAI API key:
   ```bash
   setx OPENAI_API_KEY "your_api_key_here"
   ```
4. Run the app:
   ```bash
   streamlit run app.py
   ```

## Real-time UI/UX

After startup, open the local link shown in the terminal, usually:

- `http://localhost:8501`

For production, deploy using Streamlit Cloud, Azure App Service, or another managed Python web host.

## Notes

- If `OPENAI_API_KEY` is not set, the app still runs in demo mode with structured fallback guidance.
- The app includes an accessibility mode for larger text, improved contrast, and screen-friendly layout.
- The app caches repeated AI prompt responses for faster operation and better efficiency.
- The app is designed for rapid prototyping and can be extended with event-specific venue maps, real-time sensor feeds, and official World Cup incident data.
