# tools.py
import os
import json
from github import Github
import numpy as np

from dotenv import load_dotenv
from logger_config import logger

load_dotenv()

# --- GitHub API Setup ---
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN environment variable not set!")

g = Github(GITHUB_TOKEN)
REPO_NAME = os.getenv("GITHUB_REPO")
if not REPO_NAME:
    raise ValueError("GITHUB_REPO environment variable not set!")
repo = g.get_repo(REPO_NAME)

# --- Embedding Model Setup (Lazy Loaded) ---
embedding_model = None

def get_embedding_model():
    """Initializes and returns the embedding model, loading it only once."""
    global embedding_model
    if embedding_model is None:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading embedding model for the first time...")
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("Model loaded.")
    return embedding_model

# --- In-Memory Cache ---
issues_cache = None
embeddings_cache = None

def get_issues_and_embeddings():
    """Fetches issues and calculates embeddings, with caching."""
    global issues_cache, embeddings_cache
    if issues_cache is not None and embeddings_cache is not None:
        return issues_cache, embeddings_cache

    logger.info("Fetching issues from GitHub and calculating embeddings...")
    open_issues = repo.get_issues(state='open')
    
    issues_data = []
    issue_texts = []
    
    for issue in open_issues:
        full_text = f"Title: {issue.title}\nBody: {issue.body}"
        issues_data.append({'number': issue.number, 'title': issue.title, 'text': full_text})
        issue_texts.append(full_text)
    
    if not issue_texts:
        issues_cache = []
        embeddings_cache = np.array([])
        return issues_cache, embeddings_cache

    model = get_embedding_model()
    embeddings = model.encode(issue_texts, convert_to_tensor=False)
    
    issues_cache = issues_data
    embeddings_cache = np.array(embeddings)
    logger.debug("...done.")
    return issues_cache, embeddings_cache

# --- Tool Definitions ---

def search_issues(query: str, exclude_issue_number: int) -> str:
    """Searches for GitHub issues semantically similar to a new issue's title."""
    from sklearn.metrics.pairwise import cosine_similarity
    
    issues, issue_embeddings = get_issues_and_embeddings()

    # Filter out the issue we want to exclude before doing any comparisons
    filtered_indices = [i for i, issue in enumerate(issues) if issue['number'] != exclude_issue_number]

    if len(filtered_indices) < 1: return "Not enough existing issues to search for duplicates."

    filtered_issues = [issues[i] for i in filtered_indices]
    filtered_embeddings = issue_embeddings[filtered_indices]
    
    model = get_embedding_model()
    query_embedding = model.encode([query], convert_to_tensor=False)
    
    # --- Perform similarity search on the FILTERED embeddings ---
    similarities = cosine_similarity(query_embedding, filtered_embeddings)
    top_indices = np.argsort(similarities[0])[-3:][::-1]
    
    results = "Found potential duplicate issues:\n"
    found_match = False
    for index in top_indices:
        issue = filtered_issues[index]
        if similarities[0][index] > 0.35:
            results += f"- Issue #{issue['number']}: {issue['title']} (Similarity: {similarities[0][index]:.2f})\n"
            found_match = True
            
    return results if found_match else "No similar issues found."

def post_comment(issue_number: int, comment_body: str) -> str:
    """Posts a comment to a specific GitHub issue."""
    try:
        issue = repo.get_issue(number=issue_number)
        issue.create_comment(comment_body)
        return f"Successfully posted comment on issue #{issue_number}. "
    except Exception as e:
        logger.error(f"An unexpected error occurred in post_comment: {e}")
        return f"An unexpected error occurred: {e}"

# --- Tool Specifications for the Agent ---
tools_specs = [
    {
        "name": "search_issues",
        "description": "Searches for GitHub issues semantically similar to a new issue's title, excluding the new issue itself.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A semantic query containing the title of the new issue."
                },
                "exclude_issue_number": {
                    "type": "integer",
                    "description": "The number of the new issue to exclude from the search results to prevent self-matching."
                }
            },
            "required": ["query", "exclude_issue_number"] 
        }
    },
    {
        "name": "post_comment",
        "description": "Posts a comment to a specific GitHub issue after finding duplicates.",
        "parameters": {
            "type": "object",
            "properties": {
                "issue_number": {
                    "type": "integer",
                    "description": "The unique number of the GitHub issue to comment on."
                },
                "comment_body": {
                    "type": "string",
                    "description": "The content of the comment to post. Should be helpful and informative."
                }
            },
            "required": ["issue_number", "comment_body"]
        }
    }
]