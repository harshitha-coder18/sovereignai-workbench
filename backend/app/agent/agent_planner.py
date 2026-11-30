from typing import Any


class AgentPlanner:

    TASK_KEYWORDS = {
        "document_qa": [
            "document", "uploaded file", "pdf", "report",
            "according to the file", "in my file",
            "from the document", "uploaded document",
        ],
        "calculation": [
            "calculate", "multiply", "divide", "percentage",
            "addition", "subtraction", "sum", "average",
        ],
        "coding": [
            "write code", "debug", "program", "function",
            "python code", "javascript code", "error in code",
        ],
    }

    def plan(self, question: str) -> dict[str, Any]:
        if not question or not question.strip():
            return {
                "task": "invalid",
                "action": "finish",
                "reason": "Question is empty.",
            }

        normalized = question.lower().strip()

        for task, keywords in self.TASK_KEYWORDS.items():
            if any(keyword in normalized for keyword in keywords):
                return {
                    "task": task,
                    "action": self._get_action(task),
                    "reason": f"Detected a {task} request.",
                }

        return {
            "task": "chat",
            "action": "normal_chat",
            "reason": "No specialized task was detected.",
        }

    @staticmethod
    def _get_action(task: str) -> str:
        actions = {
            "document_qa": "retrieve_documents",
            "calculation": "use_calculator",
            "coding": "coding_assistant",
        }

        return actions.get(task, "normal_chat")


agent_planner = AgentPlanner()
