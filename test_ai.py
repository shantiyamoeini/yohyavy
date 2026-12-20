from ai import ask_ai
import json

prompt = """
Analyze these three fictional messages:

1. Hi, does anyone have the project file?
2. I sent it yesterday. Search in the group.
3. Found it, thanks.

Return the requested JSON in English.
"""

result = ask_ai(prompt)

print(json.dumps(result, indent=2, ensure_ascii=False))