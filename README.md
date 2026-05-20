# Browser Agent 🌐🤖

**Browser Agent** is an autonomous web automation system powered by **LangGraph**, **Playwright**, and **Ollama (Qwen2.5:3b)**. It mimics human browsing behavior to navigate websites, search information, and interact with web elements to fulfill complex user requests.

---

## ✨ Key Features

- **🧠 Autonomous Reasoning**: Powered by Qwen2.5:3b via Ollama, it plans and executes tasks step-by-step.
- **🏗️ Structured Workflow**: Built on **LangGraph** for robust state management and predictable agentic loops.
- **🛠️ Rich Toolset**: Includes tools for searching, clicking, typing, scrolling, extracting text, and taking screenshots.
- **🕵️ Anti-Bot Evasion**: Configured with Playwright to bypass common automation detection.
- **💻 Local-First**: Runs locally using Ollama, ensuring privacy and cost-efficiency.

---

## 🚀 Getting Started

### Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/) installed and running.
- [Playwright](https://playwright.dev/python/docs/intro) dependencies.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/sudarshanaghade/browser-agent.git
   cd browser-agent
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Pull the LLM model:**
   ```bash
   ollama pull qwen2.5:3b
   ```

---

## 🛠️ Usage

### Interactive Mode
Launch the agent and type your task directly:
```bash
python app/main.py
```

### CLI Mode
Pass the task as a command-line argument:
```bash
python app/main.py "Find the latest news on AI agents on Google and summarize them"
```

---

## 🏗️ Architecture

The agent follows a **Think-Act** loop managed by **LangGraph**:

1.  **Think**: The LLM analyzes the task and history to decide the next action.
2.  **Act**: The chosen tool (e.g., `google_search`, `click`) is executed via Playwright.
3.  **Observe**: The result is fed back into the state for the next reasoning step.

### Available Tools
- `open_website(url)`
- `google_search(query)`
- `click(selector)`
- `type_text(selector, text)`
- `wait(seconds)`
- `extract_text(selector)`
- `scroll(direction)`
- `screenshot()`
- `go_back()`

---

## 🧪 For Researchers & Developers

- **Low Temperature**: Configured at `0.1` for deterministic JSON outputs.
- **Stateful History**: Full execution history is maintained in the `AgentState` for complex multi-step reasoning.
- **Customizable Prompts**: Modify `app/prompts.py` to tune the agent's behavior or add new tool definitions.

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to enhance the agent's capabilities.

## 📄 License

[MIT License](LICENSE)
