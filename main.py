from google import genai
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
import requests
from requests.structures import CaseInsensitiveDict
import random
import os

load_dotenv()
client = genai.Client()

MODEL = 'gemini-3.5-flash-lite'


def get_weather(city: str) -> str:
    pass  # TODO: implement, then add a declaration and register it in TOOLS


def roll_dice(sides: int) -> int:
    return random.randint(1, sides)


dice_decl = {"type": "function", "name": "roll_dice",
             "description": "Roll a die with the given number of sides",
             "parameters": {"type": "object",
                            "properties": {"sides": {"type": "integer"}},
                            "required": ["sides"]}}

TOOLS = {"roll_dice": roll_dice}   # name -> function, so adding tools is easy


def main():
    common = dict(
        model=MODEL,
        tools=[dice_decl],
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
            results = [{"type": "function_result", "name": s.name, "call_id": s.id,
                        "result": [{"type": "text", "text": str(TOOLS[s.name](**s.arguments))}]}
                       for s in calls]
            i = client.interactions.create(**common, previous_interaction_id=i.id, input=results)

        Console().print(Markdown(i.output_text))
        print()


if __name__ == "__main__":
    main()
