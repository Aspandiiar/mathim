import re


def sanitize_code(code: str) -> str:
    code = code.strip()

    # Remove surrounding Markdown fences
    code = re.sub(r"^```(?:python|py)?\s*\n", "", code)
    code = re.sub(r"\n```\s*$", "", code)

    # Remove surrounding XML-like wrappers
    code = re.sub(r"^<final_code>\s*", "", code)
    code = re.sub(r"\s*</final_code>$", "", code)

    return code.strip()