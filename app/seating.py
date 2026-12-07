"""Canonical seating preference values used throughout the booking flow."""
import re


def normalize_seating_preference(value):
    """Return a supported seating value, accepting common spacing/case variants.

    ``None`` and unrecognised values are intentionally returned unchanged so the
    domain validation layer can report a useful error to the caller.
    """
    if not isinstance(value, str):
        return value

    # Treat spaces, hyphens and underscores as formatting, not meaning:
    # "in door", "OUT-DOOR" and "any_seating" all become valid choices.
    compact = re.sub(r"[\s_-]+", "", value.casefold())
    aliases = {
        "indoor": "indoor",
        "inside": "indoor",
        "outdoor": "outdoor",
        "outside": "outdoor",
        "patio": "outdoor",
        "openair": "outdoor",
        "window": "window",
        "any": "any",
        "anyseating": "any",
    }
    return aliases.get(compact, value)
