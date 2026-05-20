import asyncio
import nest_asyncio
nest_asyncio.apply()          # Fix: allow nested event loops (LangGraph + Playwright)

from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END

from llm import query_llm
from prompts import SYSTEM_PROMPT, build_user_prompt
from browser import init_browser, close_browser, execute_tool


# ─── State Schema ─────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    task: str                   # Original user task
    history: list               # List of {action, args, observation}
    current_action: dict        # Latest LLM action dict
    observation: str            # Latest tool output
    done: bool                  # Loop exit flag
    final_result: str           # Answer when done


MAX_STEPS = 15                  # Safety cap — prevent infinite loops


# ─── Node: THINK ──────────────────────────────────────────────────────────────

def think_node(state: AgentState) -> AgentState:
    """Ask LLM what to do next given task + history."""
    prompt = build_user_prompt(state["task"], state["history"])

    print(f"\n[THINK] Step {len(state['history']) + 1}")
    action = query_llm(prompt, SYSTEM_PROMPT)
    print(f"[THINK] Action: {action}")

    return {**state, "current_action": action}


# ─── Node: ACT ────────────────────────────────────────────────────────────────

def act_node(state: AgentState) -> AgentState:
    """Execute browser tool from current_action."""
    action = state["current_action"]

    if action.get("action") == "finish":
        return {
            **state,
            "done": True,
            "final_result": action.get("result", "Task complete."),
            "observation": "FINISHED",
        }

    # Run async browser tool in sync context
    observation = asyncio.get_event_loop().run_until_complete(
        execute_tool(action)
    )
    print(f"[ACT]   Observation: {observation[:300]}")

    # Append step to history
    new_entry = {
        "action": action.get("action"),
        "args": action.get("args", {}),
        "observation": observation,
    }

    return {
        **state,
        "observation": observation,
        "history": state["history"] + [new_entry],
    }


# ─── Router: should we stop? ──────────────────────────────────────────────────

def should_continue(state: AgentState) -> str:
    if state.get("done"):
        return "end"
    if len(state["history"]) >= MAX_STEPS:
        print(f"[Agent] Max steps ({MAX_STEPS}) reached. Stopping.")
        return "end"
    return "think"


# ─── Build LangGraph ──────────────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("think", think_node)
    graph.add_node("act", act_node)

    graph.set_entry_point("think")
    graph.add_edge("think", "act")
    graph.add_conditional_edges("act", should_continue, {"think": "think", "end": END})

    return graph.compile()


# ─── Main runner ─────────────────────────────────────────────────────────────

async def run_agent(task: str) -> str:
    print(f"\n{'='*60}")
    print(f"[Agent] Task: {task}")
    print(f"{'='*60}")

    await init_browser()

    try:
        app = build_graph()
        initial_state: AgentState = {
            "task": task,
            "history": [],
            "current_action": {},
            "observation": "",
            "done": False,
            "final_result": "",
        }

        final_state = app.invoke(initial_state)
        result = final_state.get("final_result", "No result.")
        print(f"\n[Agent] RESULT: {result}")
        return result

    finally:
        await close_browser()