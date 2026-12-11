import ast


ALLOWED_IMPORTS = {
    "manimgx",
    "numpy",
    "math",
}

FORBIDDEN_CALLS = {
    "eval",
    "exec",
    "compile",
    "open",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "breakpoint",
    "input",
}


def validate_code(code: str) -> None:
    try:
        tree = ast.parse(code)

    except SyntaxError as exc:
        raise ValueError(
            f"Invalid Python syntax at line "
            f"{exc.lineno}: {exc.msg}"
        ) from exc

    scene_classes = [
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef)
        and node.name == "GeneratedScene"
    ]

    if len(scene_classes) != 1:
        raise ValueError(
            "Expected exactly one GeneratedScene class"
        )

    scene_class = scene_classes[0]

    has_scene_base = any(
        isinstance(base, ast.Attribute)
        and isinstance(base.value, ast.Name)
        and base.value.id == "m"
        and base.attr == "Scene"
        for base in scene_class.bases
    )

    if not has_scene_base:
        raise ValueError(
            "GeneratedScene must inherit from m.Scene"
        )

    has_construct = any(
        isinstance(node, ast.FunctionDef)
        and node.name == "construct"
        for node in scene_class.body
    )

    if not has_construct:
        raise ValueError(
            "GeneratedScene must implement construct()"
        )

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):
            for alias in node.names:
                module = alias.name

                if module not in ALLOWED_IMPORTS:
                    raise ValueError(
                        f"Forbidden import: {alias.name}"
                    )

        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""

            if node.level or module not in ALLOWED_IMPORTS:
                raise ValueError(
                    f"Forbidden import: {node.module}"
                )

        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in FORBIDDEN_CALLS:
                    raise ValueError(
                        f"Forbidden call: {node.func.id}"
                    )