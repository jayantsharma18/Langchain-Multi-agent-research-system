# NeuroResearch AI

NeuroResearch AI is an open-source, multi-agent research assistant. Enter a topic in the Streamlit app and it searches the web, extracts content from a relevant page, drafts a structured report, and asks a critic model to review the result.

<img width="1438" height="831" alt="Screenshot 2026-12-28 at 19 32 42" src="https://github.com/user-attachments/assets/7b439874-eb3f-41cc-8c83-56314311188d" />

🚀 **[Live Demo](https://neuro-research-ai.onrender.com/)** | 📄 **[Sample Report](examples/sample_report.md)**

## Features

- Search for current information with Tavily.
- Extract readable article content from web pages.
- Generate structured research reports with an OpenAI chat model.
- Review the report and provide a score, strengths, and improvement suggestions.
- View search results, extracted content, report, and critique in the app.
- Download the report as a Markdown file.

## Technologies

- **Python 3.11**
- **Streamlit** for the web interface
- **LangChain** and **LangChain OpenAI** for agents and model chains
- **OpenAI GPT-4o mini** for research and report generation
- **Tavily** for web search
- **Requests**, **Trafilatura**, **Readability**, and **BeautifulSoup** for fetching and extracting web content
- **python-dotenv** for loading local environment variables

## Getting started

### Prerequisites

- Python 3.11
- An [OpenAI API key](https://platform.openai.com/api-keys)
- A [Tavily API key](https://tavily.com/)

### Install

Clone the repository and enter the project directory:

```bash
git clone https://github.com/jayantsharma18/Langchain-Multi-agent-research-system.git
cd Langchain-Multi-agent-research-system
```

Create and activate a virtual environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate it with:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configure API keys

Create a `.env` file in the project root and set your keys:

```dotenv
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keep this file private. Do not commit API keys or other secrets; `.env` is excluded by `.gitignore`.

### Run the app

```bash
streamlit run app.py
```

Streamlit will print a local URL to open in your browser. Enter a research topic and select **Launch Research**.

The non-interactive pipeline can also be run with:

```bash
python main.py
```

`main.py` currently runs the sample topic defined in that file.


## Architecture

The diagram follows a research request from the Streamlit UI through orchestration, agents, tools, and results. The agents run sequentially.

```text
              +-------------------------+
              | Streamlit UI (app.py)   |
              +------------+------------+
                           |
                           v
              +-------------------------+
              | Research pipeline       |
              | app.py / pipeline.py    |
              +------------+------------+
                           |
                           v
              +-------------------------+       +-------------------------+
              | Search Agent            |------>| Tavily web_search tool  |
              +------------+------------+       +-------------------------+
                           |
                           v
              +-------------------------+       +-------------------------+
              | Reader Agent            |------>| scrape_url + extractors |
              +------------+------------+       | HTTP fetch + extractors |
                           |                     +-------------------------+
                           v
              +-------------------------+
              | Writer Chain            |
              +------------+------------+
                           |
                           v
              +-------------------------+
              | Critic Chain            |
              +------------+------------+
                           |
                           v
              +-------------------------+
              | Results in Streamlit    |
              | Report, critique,       |
              | sources, Markdown export|
              +-------------------------+
```

The search and reader agents and the writer and critic chains are defined in `src/agents/agents.py`. Search and scraping tools are implemented in `src/tools/tools.py`. The Streamlit app displays the final results; the same workflow can also run from `main.py` through `src/pipelines/pipeline.py`.

## Project structure

```text
.
├── app.py                  # Streamlit application
├── main.py                 # Simple command-line pipeline entry point
├── requirements.txt        # Python dependencies
└── src/
    ├── agents/             # Search/reader agents and writer/critic chains
    ├── pipelines/          # Programmatic research pipeline
    └── tools/              # Tavily search and web-page scraping tools
```

## Notes

- The OpenAI model is configured as `gpt-4o-mini` in `src/agents/agents.py`.
- Running research makes requests to OpenAI, Tavily, and websites selected for scraping. Their usage limits, costs, and availability apply.
- AI-generated research can be incomplete or inaccurate. Verify important claims and source material independently.

## License

This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE) for details.

## Acknowledgments

- Built with [LangChain](https://www.langchain.com/)
- Search powered by [Tavily](https://tavily.com/)
- UI built with [Streamlit](https://streamlit.io/)
- Inspired by agentic AI research patterns

## Support

For support, open an [issue on GitHub](https://github.com/jayantsharma18/Langchain-Multi-agent-research-system/issues) or contact the maintainers.

**Happy Researching! 🚀**
