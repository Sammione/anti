from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from ..config import settings
from ..tools.git_tools import GitManager
from ..tools.github_tools import GitHubManager
from ..tools.sandbox_tools import execute_in_sandbox, run_tests
from ..tools.repo_tools import list_repo_structure, read_file_content
import os
import asyncio

class AgentState(TypedDict):
    task: str
    plan: List[str]
    current_step: int
    code_changes: List[str]
    errors: List[str]
    iterations: int
    branch_name: str
    repo_path: str
    codebase_context: str
    proposals: List[dict] # Added for architectural debate

llm = ChatOpenAI(model=settings.LLM_MODEL, api_key=settings.OPENAI_API_KEY)

# Council of Architects (Fallback to OpenAI if keys missing)
council_members = []
if settings.OPENAI_API_KEY:
    council_members.append(("OpenAI", ChatOpenAI(model="gpt-4o", api_key=settings.OPENAI_API_KEY)))
if settings.ANTHROPIC_API_KEY:
    council_members.append(("Anthropic", ChatAnthropic(model="claude-3-5-sonnet-20240620", api_key=settings.ANTHROPIC_API_KEY)))
if settings.GOOGLE_API_KEY:
    council_members.append(("Google", ChatGoogleGenerativeAI(model="gemini-1.5-pro", google_api_key=settings.GOOGLE_API_KEY)))

# If only OpenAI is present, use specialized agents to simulate debate
if len(council_members) < 2:
    council_members = [
        ("Lead-Architect", ChatOpenAI(model="gpt-4o", api_key=settings.OPENAI_API_KEY)),
        ("System-Design-Specialist", ChatOpenAI(model="gpt-4o", api_key=settings.OPENAI_API_KEY, temperature=0.7)),
        ("Security-Analyst", ChatOpenAI(model="gpt-4o", api_key=settings.OPENAI_API_KEY, temperature=0.2))
    ]

def researcher(state: AgentState):
    """Prepares the workspace: either clones existing or initializes a new software project."""
    repo_url = settings.GITHUB_REPOSITORY
    
    if repo_url and "/" in repo_url:
        # Scenario A: Brownfield (Existing Repo)
        git_mgr = GitManager(repo_url, state['repo_path'])
        git_mgr.clone_or_pull()
        structure = list_repo_structure(state['repo_path'])
        prompt = f"Given this repo structure:\n{structure}\n\nAnd this task: {state['task']}\nWhich files should I read to understand the context? Return a comma-separated list of paths."
        response = llm.invoke([SystemMessage(content=prompt)])
        files_to_read = [f.strip() for f in response.content.split(",") if f.strip()]
        
        context = []
        for f in files_to_read:
            content = read_file_content(state['repo_path'], f)
            context.append(f"FILE: {f}\nCONTENT:\n{content}")
        state['codebase_context'] = "\n\n".join(context)
    else:
        # Scenario B: Greenfield (Full Software Creation)
        os.makedirs(state['repo_path'], exist_ok=True)
        # Initialize a basic git repo locally
        import git
        git.Repo.init(state['repo_path'])
        state['codebase_context'] = "NEW PROJECT: Starting from scratch. No existing code."
    
    return state

def planner(state: AgentState):
    """
    COUNCIL OF ARCHITECTS: The Proposer Phase
    Each model proposes a plan based on the task and context.
    """
    proposals = []
    task = state['task']
    context = state['codebase_context']
    
    for name, model in council_members:
        prompt = f"System: You are architect {name}. Task: {task}. Context: {context}. Propose a software architecture and implementation plan. Be surgical."
        response = model.invoke([HumanMessage(content=prompt)])
        proposals.append({"architect": name, "plan": response.content})
        
    state['proposals'] = proposals
    return state

def debater(state: AgentState):
    """
    COUNCIL OF ARCHITECTS: The Consensus Phase
    One lead model reviews all proposals and merges them into the ultimate 'Elite Plan'.
    """
    all_plans = "\n\n".join([f"Proposal from {p['architect']}:\n{p['plan']}" for p in state['proposals']])
    prompt = f"""You are the Grand Architect. We have multiple architectural proposals for this task:
    {all_plans}
    
    CRITIQUE these plans. Identify common strengths and merge them into a single, high-performance, and secure implementation plan.
    
    Your plan must be a detailed line-by-line list of files and logic. Return only the final merged plan."""
    
    response = llm.invoke([SystemMessage(content=prompt)])
    state['plan'] = [line.strip() for line in response.content.split("\n") if line.strip()]
    return state

def coder(state: AgentState):
    """Generates and applies the actual code changes."""
    step = state['plan'][state['current_step']]
    
    # Context gathering (simplified)
    prompt = f"""Task: {state['task']}
    Current Step: {step}
    Previous Errors: {state['errors']}
    
    You must output the exact file content for any files you want to create or modify.
    Format your response as:
    FILE: path/to/file
    CONTENT:
    ...code...
    END_FILE
    """
    response = llm.invoke([SystemMessage(content=prompt)])
    
    # Parse and write files
    content = response.content
    import re
    files = re.findall(r"FILE: (.*?)\nCONTENT:\n(.*?)\nEND_FILE", content, re.DOTALL)
    
    for path, code in files:
        full_path = os.path.join(state['repo_path'], path.strip())
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(code.strip())
            
    state['code_changes'].append(response.content)
    return state

def tester(state: AgentState):
    """Runs tests and linting in the sandbox."""
    result = run_tests(state['repo_path'])
    if result['exit_code'] != 0:
        state['errors'].append(f"TEST FAILURE: {result['output']}")
    else:
        state['errors'] = []
    return state

def reviewer(state: AgentState):
    """
    PREMIUM FEATURE: Enterprise Reviewer Node.
    Audits code for architectural consistency, security, and best practices.
    """
    all_code = "\n".join(state['code_changes'])
    prompt = f"""You are a Principal Software Architect. Audit this code:
    {all_code}
    
    Check for:
    1. Security vulnerabilities (hardcoded secrets, SQLi).
    2. Coding standards (naming, docstrings).
    3. Logical errors.
    
    If it is PERFECT, return 'PASSED'. 
    If there are issues, return a detailed list of corrections."""
    
    response = llm.invoke([SystemMessage(content=prompt)])
    
    if "PASSED" not in response.content:
        state['errors'].append(f"ARCHITECT REVIEW ERROR: {response.content}")
    
    return state

def git_pusher(state: AgentState):
    """Commits and pushes changes."""
    git_mgr = GitManager(settings.GITHUB_REPOSITORY, state['repo_path'])
    git_mgr.create_branch(state['branch_name'])
    git_mgr.commit_and_push(f"Auto-commit: {state['task']}", state['branch_name'])
    
    gh_mgr = GitHubManager()
    pr_url = gh_mgr.create_pull_request(
        title=f"AI Dev: {state['task']}",
        body=f"Automated PR for task: {state['task']}\n\nPlan:\n" + "\n".join(state['plan']),
        head=state['branch_name']
    )
    return {**state, "pr_url": pr_url}

# Define the Graph
workflow = StateGraph(AgentState)

workflow.add_node("researcher", researcher)
workflow.add_node("planner", planner)
workflow.add_node("debater", debater) # Multi-model debate
workflow.add_node("coder", coder)
workflow.add_node("tester", tester)
workflow.add_node("reviewer", reviewer)
workflow.add_node("git_pusher", git_pusher)

workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "planner")
workflow.add_edge("planner", "debater") # Planner -> Debater 
workflow.add_edge("debater", "coder")   # Debater -> Coder (Elite Plan)
workflow.add_edge("coder", "tester")
workflow.add_edge("tester", "reviewer")

def should_continue(state: AgentState):
    """
    Decides whether to move to the next plan step, 
    retry the current step due to errors, or finish.
    """
    if state['errors'] and state['iterations'] < 3:
        state['iterations'] += 1
        return "coder"
    
    # If no errors, increment step and check if plan is finished
    state['current_step'] += 1
    state['iterations'] = 0 # Reset iterations for next step
    
    if state['current_step'] < len(state['plan']):
        return "coder"
        
    return "git_pusher"

workflow.add_conditional_edges("reviewer", should_continue, {
    "coder": "coder",
    "git_pusher": "git_pusher"
})
workflow.add_edge("git_pusher", END)

app_graph = workflow.compile()
