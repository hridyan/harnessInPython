import random


def roll_dice(sides: int) -> int:
    return random.randint(1, sides)


dice_decl = {"type": "function", "name": "roll_dice",
             "description": "Roll a die with the given number of sides",
             "parameters": {"type": "object",
                            "properties": {"sides": {"type": "integer"}},
                            "required": ["sides"]}}
