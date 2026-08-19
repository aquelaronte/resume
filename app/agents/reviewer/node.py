from app.types.state import ExecutionState


def reviewer_node(state: ExecutionState) -> dict:
    generated_cv = state['generated_cv']
