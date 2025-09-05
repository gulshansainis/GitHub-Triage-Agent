# GitHub Triage Agent

An autonomous AI agent that uses a "Plan and Execute" strategy to identify and report potential duplicate issues in a GitHub repository.

---

### Why it Matters

This project demonstrates a senior-level approach to AI engineering by moving beyond simple model calls to building a complete, autonomous system. The agent can reason, create a multi-step plan, and use custom-built tools to interact with external APIs to solve a real-world problem for development teams: reducing the time spent on issue triage.


### Demo
![Demo GIF showing the comparison](demo.gif)

### How it Works

The agent is built from scratch without relying on mainstream agentic frameworks, showcasing a deep understanding of the core principles of agentic workflows.

1.  **Plan Generation:** Given a task, the agent first queries an LLM (e.g., Gemma) to generate a clear, step-by-step plan.
2.  **Tool Execution Loop:** The agent then enters a loop to execute the plan. It uses an LLM as its "reasoning engine" to decide which tool to use next based on the plan and the results of previous steps.
3.  **Custom Tools:** The agent is equipped with two powerful, custom-built tools:
    *   `search_issues`: Uses sentence-transformer models to perform a **semantic search** for similar issues, going beyond simple keyword matching. It is "self-aware," excluding the target issue from its own search.
    *   `post_comment`: Uses the GitHub API to post its findings directly to the relevant issue, closing the loop.

### Key Technical Achievements

*   **Custom Agent Loop:** Full implementation of a "Plan and Execute" agentic loop.
*   **Semantic Tooling:** Integration of sentence-embedding models for robust semantic search.
*   **Robust Engineering:** Tools are designed to be foolproof (e.g., the `exclude_issue_number` feature).
*   **Modular & Scalable:** The codebase is separated by concern (`agent`, `tools`, `llm_api`), making it easy to add new tools or LLM providers.

### How to Run

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/gulshansainis/GitHub-Triage-Agent.git
    cd GitHub-Triage-Agent
    ```
2.  **Create a virtual environment and install dependencies:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
3.  **Set up your environment variables:**
    *   Create a `.env` file by copying the example: `cp .env.example .env` (You should create a `.env.example` file).
    *   Add your GitHub Personal Access Token and the target repository name to the `.env` file.
    ```
    GITHUB_TOKEN="ghp_..."
    GITHUB_REPO="your-username/your-repo"
    ```
4.  **Run the agent:**
    ```bash
    python agent.py
    ```