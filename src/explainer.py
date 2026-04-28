from typing import Dict, List


def format_explanation(song: Dict, reasons: List[str], user_prefs: Dict) -> str:
    """
    Produce a readable explanation string for a recommendation.
    """
    if not reasons:
        return "Matched by overall similarity in the retrieved candidate set."

    prefix_bits = []
    if user_prefs.get("genre"):
        prefix_bits.append(f"genre={user_prefs['genre']}")
    if user_prefs.get("mood"):
        prefix_bits.append(f"mood={user_prefs['mood']}")

    prefix = f"Targeted ({', '.join(prefix_bits)}). " if prefix_bits else ""
    return prefix + " | ".join(reasons)
