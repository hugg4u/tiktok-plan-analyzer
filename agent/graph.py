"""
Agent Graph Definition
======================
LangGraph workflow for the TikTok Travel Planner agent.
Uses ReAct pattern: the LLM decides which tools to call based on user input.
"""

import os
import json
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState
from agent.prompts import SYSTEM_PROMPT

# Import all MCP server tools as LangChain tools
from agent.tools import get_all_tools


def create_agent_graph():
    """Create and compile the LangGraph ReAct agent.

    The agent uses a ReAct loop:
    1. LLM receives user message + system prompt
    2. LLM decides to call tools or respond directly
    3. If tools called → execute tools → return results to LLM
    4. LLM processes tool results and either calls more tools or responds
    5. Loop continues until LLM responds without tool calls

    Returns:
        Compiled LangGraph graph with memory checkpointer.
    """
    # Get all available tools
    tools = get_all_tools()

    # Initialize LLM with tool binding
    llm = ChatOllama(
        model=os.getenv("OLLAMA_TEXT_MODEL", "llama3.2:8b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0.1,
    ).bind_tools(tools)

    # Define the agent node (calls LLM)
    def agent_node(state: AgentState):
        """Call the LLM with current messages and system prompt."""
        messages = state["messages"]

        # Prepend system prompt if not already there
        if not messages or messages[0].type != "system":
            from langchain_core.messages import SystemMessage
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

        response = llm.invoke(messages)
        return {"messages": [response]}

    # Define routing logic
    def should_continue(state: AgentState):
        """Decide whether to call tools or end."""
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    # Build graph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    # Add edges
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    # Compile with memory
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


# Singleton compiled graph
_graph = None


def get_graph():
    """Get or create the compiled agent graph."""
    global _graph
    if _graph is None:
        _graph = create_agent_graph()
    return _graph
