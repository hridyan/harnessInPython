from .dice import roll_dice, dice_decl
from .geocode import geocode, geocode_decl
from .weather import get_weather, weather_decl
# Each entry: (function, declaration). Add new tools here.
_REGISTRY = [
    (roll_dice, dice_decl),
    (geocode, geocode_decl),
    (get_weather, weather_decl)
]

TOOLS = {decl["name"]: fn for fn, decl in _REGISTRY}   # name -> function
DECLARATIONS = [decl for _, decl in _REGISTRY]          # passed to the model
