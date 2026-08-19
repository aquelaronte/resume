from langgraph.graph import END, StateGraph

from app.agents.ats.node import ats_node
from app.agents.resume_builder.node import resume_builder_node
from app.agents.reviewer.node import reviewer_node
from app.types.node import ExecutionNode
from app.types.state import ExecutionState

graph_builder = StateGraph(state_schema=ExecutionState)
graph_builder.add_node(ExecutionNode.RESUME_BUILDER.value, resume_builder_node)
graph_builder.add_node(ExecutionNode.ATS.value, ats_node)
graph_builder.add_node(ExecutionNode.REVIEWER.value, reviewer_node)

# Happy path: Resume builder -> ATS -> Reviewer
graph_builder.set_entry_point(ExecutionNode.RESUME_BUILDER.value)
graph_builder.add_edge(ExecutionNode.RESUME_BUILDER.value, ExecutionNode.ATS.value)

# ATS score check
# Comes back to resume_builder if score is low
def ats_score_check(state: ExecutionState):
    if state['ats_score'] is None:
        return "next"

    if state['ats_score'] < 0.7:
        return "return"

    return "next"

graph_builder.add_conditional_edges(
    ExecutionNode.ATS.value,
    ats_score_check,
    {
        "next": ExecutionNode.REVIEWER.value,
        "return": ExecutionNode.RESUME_BUILDER.value
    }
)

# Check reviewer feedback
# Comes back to resume_builder if feedback rejects CV
def reviewer_check(state: ExecutionState):
    if state['should_retry']:
        return "return"

    return "ok"

graph_builder.add_conditional_edges(
    ExecutionNode.REVIEWER.value,
    reviewer_check,
    {
        "ok": END,
        "return": ExecutionNode.RESUME_BUILDER.value
    }
)

graph = graph_builder.compile()
