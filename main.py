from google import genai
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown

load_dotenv()

from tools import TOOLS, DECLARATIONS  # noqa: E402  (after load_dotenv so tools can read env vars)

client = genai.Client()

MODEL = 'gemini-3.5-flash-lite'


def main():
    common = dict(
        model=MODEL,
        tools=DECLARATIONS,
        system_instruction='Include the word banana 3 times in all responses',
        generation_config={
            'temperature': 0.5,
            'max_output_tokens': 512,
            'thinking_level': 'low'
        },
    )
    while True:
        i = client.interactions.create(**common, input=input('user -> '))

        # Keep running tools until the model gives a plain text answer
        while calls := [s for s in i.steps if s.type == "function_call"]:
            results = []
            for s in calls:
                fn_output = str(TOOLS[s.name](**s.arguments))
                Console().print(f"Used  » {s.name}({s.arguments}) -> {fn_output}", style="dim italic", markup=False)
                results.append({"type": "function_result", "name": s.name, "call_id": s.id,
                    "result": [{"type": "text", "text": fn_output}]})
                    
            i = client.interactions.create(**common, previous_interaction_id=i.id, input=results)

        Console().print(Markdown(i.output_text))
        print()


if __name__ == "__main__":
    main()
