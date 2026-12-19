from google import genai
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
import inspect
import requests

load_dotenv()

from tools import TOOLS, DECLARATIONS  # noqa: E402  (after load_dotenv so tools can read env vars)

client = genai.Client()

MODEL = 'gemini-3.5-flash-lite'
MAX_TOOL_ROUNDS = 8   # max rounds of tool calls per prompt


def run_tool(name: str, args: dict | None) -> str:
    """Run one tool call. Never raises: every failure becomes a message the model can read."""
    args = args or {}

    # Checked up front, so a KeyError/TypeError from *inside* a tool isn't mistaken for these
    if name not in TOOLS:
        return f"Error: unknown tool '{name}'. Available tools: {', '.join(TOOLS)}"
    fn = TOOLS[name]
    try:
        inspect.signature(fn).bind(**args)
    except TypeError as e:
        return f"Error: bad arguments for '{name}': {e}"

    try:
        return str(fn(**args))
    except requests.exceptions.Timeout:
        return f"Error: '{name}' timed out waiting for an external service. Try again later."
    except requests.exceptions.ConnectionError:
        return f"Error: '{name}' could not connect to an external service (no internet or service down)."
    except requests.exceptions.HTTPError as e:
        return f"Error: '{name}' got an HTTP error from an external service: {e}"
    except requests.exceptions.JSONDecodeError:   # resp.json() on a response that isn't JSON
        return f"Error: '{name}' got a response from an external service that wasn't valid JSON."
    except requests.exceptions.RequestException as e:
        return f"Error: '{name}' failed while making a web request: {type(e).__name__}: {e}"
    except ValueError as e:   # bad values, e.g. random.randint(1, 0) for a 0-sided die
        return f"Error: '{name}' got an invalid value or unreadable response: {e}"
    except (KeyError, IndexError, TypeError, AttributeError) as e:
        return f"Error: '{name}' got data in an unexpected shape (likely a bug in the tool): {type(e).__name__}: {e}"
    except Exception as e:    # anything else, so one broken tool can't crash the harness
        return f"Error: '{name}' failed unexpectedly: {type(e).__name__}: {e}"


def main():
    common = dict(
        model=MODEL,
        tools=DECLARATIONS,
        system_instruction='Write all responses in heavily Victorian English. Prefer Tools over Memory',
        generation_config={
            'temperature': 0.5,
            'max_output_tokens': 512,
            'thinking_level': 'low'
        },
    )
    surviving_id = None
    while True:
        i = client.interactions.create(**common, input=input('user -> '),previous_interaction_id=surviving_id)
        tool_call_count=0
        # Keep running tools until the model gives a plain text answer
        while (calls := [s for s in i.steps if s.type == "function_call"]) and tool_call_count < MAX_TOOL_ROUNDS:            
            results = []
            for s in calls:
                fn_output = run_tool(s.name, s.arguments)
                Console().print(f"Used  » {s.name}({s.arguments}) -> {fn_output}", style="dim italic", markup=False)
                results.append({"type": "function_result", "name": s.name, "call_id": s.id,
                    "result": [{"type": "text", "text": fn_output}]})
            tool_call_count += 1
            i = client.interactions.create(**common, previous_interaction_id=i.id, input=results)

        if calls:  # loop ended because of the limit, so answer the pending calls and ask for a final reply
            Console().print(f"Tool limit ({MAX_TOOL_ROUNDS} rounds) reached", style="dim italic")
            stop = [{"type": "function_result", "name": s.name, "call_id": s.id,
                     "result": [{"type": "text", "text": "Tool limit reached. Answer with what you have."}]} for s in calls]
            i = client.interactions.create(**common, previous_interaction_id=i.id, input=stop)

        surviving_id = i.id
        Console().print(Markdown(i.output_text))
        print()


if __name__ == "__main__":
    main()
