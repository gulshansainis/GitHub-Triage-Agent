import json
from llm_api import call_llm
from tools import tools_specs, search_issues, post_comment
from logger_config import logger

def run_agent(query: str, provider: str = "ollama", model: str = "gemma3:4b"):
    """
    Runs a simple agent loop to process a query and use tools.
    """

    # 1. Initial prompt construction
    example_json = {
        "tool": "search_issues",
        "args": {"query": "a new issue title"}
    }
    system_prompt = f"""You are a helpful GitHub Triage Assistant. Your mission is to find and report duplicate issues.

You have access to the following tools. Please use them when necessary by responding with a JSON object containing the tool name and its arguments.

For example:
{json.dumps(example_json, indent=2)}

Here are the available tools:
{json.dumps(tools_specs, indent=2)}
"""

    # 2. Create a plan
    planning_prompt = f"""Based on the user's request, create a step-by-step plan to achieve the goal.

The user's request is: {query}

The available tools are: {json.dumps(tools_specs, indent=2)}

Respond with a clear, human-readable list of steps. Do not use JSON.

Your response should look like this:
1. First step
2. Second step
3. Third step

Rules to create plan:
- Make sure to think about which tools to use and in what order.
- Do not execute any steps yet; just provide the plan.
- Remember to consider edge cases and how to handle them.
- Each steo should be concise and actionable i.e. max 70 characters.
"""
    
    logger.info("Generating Plan...")
    try:
        plan_response = call_llm(provider, model, planning_prompt)
    except Exception as e:
        logger.error(f"Error generating plan: {e}")
        return

    logger.info("--- Agent's Plan ---")
    plan = [step.strip() for step in plan_response.split('\n') if step.strip() and step.strip()[0].isdigit()]
    for step in plan:
        logger.info(step)
        
    # Add the plan to the conversation history
    plan_str = "\n".join(plan)
    
    conversation_history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query},
        {"role": "assistant", "content": f"OK. Here is my plan:\n{plan_str}"},
        {"role": "user", "content": "Please proceed with the plan."}
    ]

    # 3. Agent loop
    for i in range(5): # Limit the number of iterations
        prompt = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])

        # To see the full conversation history for debugging, uncomment the following line:
        # logger.debug(prompt)
        
        logger.debug(f"\n{'='*50} Iteration {i+1}\n")
        logger.debug(f"[To LLM] => Provider: {provider}, Model: {model}")
        
        # On subsequent loops, we only print the last message to keep the output concise
        if len(conversation_history) > 4: # Updated this to account for plan in history
            last_message = conversation_history[-1]
            logger.debug(f"[To LLM] => Prompt: \n{last_message['role']}: {last_message['content']}\n")
        else:
            # On the first loop, we print the full prompt
            logger.debug(f"[To LLM] => Prompt: \n{prompt}\n")
        try:
            response_text = call_llm(provider, model, prompt)
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            return
            
        logger.debug(f"--- LLM Response: ---" + response_text)

        # 4. Parse for tool calls
        try:
            # The model might return a JSON object wrapped in markdown
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
                
            tool_call = json.loads(response_text)
            
            if "tool" in tool_call and "args" in tool_call:
                tool_name = tool_call["tool"]
                tool_args = tool_call["args"]

                if tool_name in [t['name'] for t in tools_specs]:
                    logger.info(f"Executing Tool: {tool_name} with args {tool_args}")
                    
                    # 5. Execute the tool
                    if tool_name == "search_issues":
                        tool_result = search_issues(**tool_args)
                    elif tool_name == "post_comment":
                        tool_result = post_comment(**tool_args)
                    else:
                        tool_result = "Unknown tool"

                    logger.info(f"--- Tool Result: {tool_result} ---")
                    conversation_history.append({"role": "assistant", "content": response_text})
                    conversation_history.append({"role": "user", "content": f"Tool result: {tool_result}"})
                    continue # Go to the next loop iteration
                else:
                    logger.warning(f"Unknown tool: {tool_name}")
                    
        except (json.JSONDecodeError, IndexError):
            # If the response is not a JSON tool call, assume it's the final answer
            logger.info("--- Final Answer ---")
            logger.info(response_text)
            return

    logger.info("--- Agent run complete (max iterations reached) ---")


if __name__ == "__main__":

    # ideally this would come from a webhook or similar
    new_issue_title = "User cannot sign in with correct password"
    target_issue_number = 5

    agent_query = f"""
    A new issue has been submitted with the title '{new_issue_title}' and the number {target_issue_number}.
    Please search for potential duplicates. When you use the search_issues tool, you must use the 'exclude_issue_number' parameter to avoid finding the issue itself.
    If you find any duplicates, post a comment on the new issue (#{target_issue_number}) that lists their numbers and titles.
    """
    
    logger.info(f"--- Running Agent for query: ---\n{agent_query}\n\n")
    run_agent(agent_query)