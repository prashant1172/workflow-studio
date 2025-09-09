# backend/app/services/orchestrator.py
from typing import List, Dict, Any, Optional
from app.services.vectorstore import query_similar
from app.services.llm import chat

def _find_node_by_label(nodes: List[Dict[str, Any]], label: str) -> Optional[Dict]:
    for n in nodes:
        if n.get("data", {}).get("label") == label:
            return n
    return None

def _build_adj(edges: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    adj = {}
    for e in edges:
        adj.setdefault(e["source"], []).append(e["target"])
    return adj

def execute_workflow(nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]], query: str, override_prompt: Optional[str]=None) -> str:
    """
    Very simple executor:
     - Start from UserQuery node; traverse edges in straightforward depth-first order.
     - When hitting KnowledgeBase, retrieve top-k docs and append to context.
     - When hitting LLM Engine, call chat() with context and optional node config.
     - Output returns the last produced text.
    """
    node_map = {n["id"]: n for n in nodes}
    start_node = _find_node_by_label(nodes, "UserQuery")
    if not start_node:
        return "Error: Workflow has no UserQuery node."

    adj = _build_adj(edges)
    visited = set()
    stack = [start_node["id"]]
    current_query = query
    last_response = ""

    while stack:
        nid = stack.pop(0)  # BFS like
        if nid in visited:
            continue
        visited.add(nid)
        node = node_map.get(nid)
        label = node.get("data", {}).get("label", "")

        if label == "KnowledgeBase":
            # retrieve context
            docs = query_similar(current_query, k=4)
            context_text = "\n\n".join([d["text"] for d in docs])
        else:
            context_text = ""

        if label == "LLM Engine":
            cfg = node.get("data", {}).get("config", {}) or {}
            custom_prompt = override_prompt or cfg.get("prompt", "")
            use_search = bool(cfg.get("webSearch", False))
            prompt_text = custom_prompt if custom_prompt else current_query
            response = chat(prompt_text, context=context_text, with_search=use_search)
            last_response = response
            # set the response as current_query forwarded to next nodes
            current_query = response

        # push next nodes
        for nxt in adj.get(nid, []):
            if nxt not in visited:
                stack.append(nxt)

    # if last_response empty, maybe Output node just displays current_query
    return last_response or current_query
