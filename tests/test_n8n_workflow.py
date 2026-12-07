import json
from pathlib import Path


WORKFLOW_PATH = Path(__file__).parents[1] / "n8n" / "assignment_reminder_workflow.json"


def test_canvas_workflow_has_expected_nodes_and_connections():
    workflow = json.loads(WORKFLOW_PATH.read_text())
    names = {node["name"] for node in workflow["nodes"]}
    expected = {
        "Manual Trigger",
        "Fetch Canvas Calendar",
        "Parse Canvas Assignments",
        "Validate and Prioritize",
        "Select Next Assignment",
        "OpenAI Reminder (Optional)",
        "Safe Reminder Output",
        "Execution Summary",
    }
    assert names == expected

    for source, ports in workflow["connections"].items():
        assert source in names
        for lanes in ports.values():
            for lane in lanes:
                for connection in lane:
                    assert connection["node"] in names


def test_canvas_feed_and_openai_key_are_environment_references_only():
    workflow_text = WORKFLOW_PATH.read_text()
    assert "$env.CANVAS_ICAL_URL" in workflow_text
    assert "$env.OPENAI_API_KEY" in workflow_text
    private_feed_prefix = "psu.instructure.com/feeds/calendars/" + "user_"
    assert private_feed_prefix not in workflow_text
    assert "sk-" not in workflow_text
