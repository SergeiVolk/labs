"""Базовая проверка структуры openapi.yaml (OpenAPI 3.x) без внешних зависимостей, кроме PyYAML.

Проверяет: версию, info, paths, ≥ 4 операций, уникальные operationId, наличие responses,
объявление path-параметров, разрешимость всех $ref.
Запуск: python scripts/validate_spec.py [openapi.yaml]
"""
import pathlib
import re
import sys

import yaml

METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def iter_refs(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                yield value
            else:
                yield from iter_refs(value)
    elif isinstance(node, list):
        for item in node:
            yield from iter_refs(item)


def resolve(spec, ref):
    if not ref.startswith("#/"):
        return None
    node = spec
    for part in ref[2:].split("/"):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def validate(spec):
    errors = []
    if not str(spec.get("openapi", "")).startswith("3."):
        errors.append("openapi: версия должна быть 3.x")
    info = spec.get("info") or {}
    for key in ("title", "version"):
        if not info.get(key):
            errors.append(f"info.{key} обязателен")
    paths = spec.get("paths")
    if not isinstance(paths, dict) or not paths:
        errors.append("paths: пусто или отсутствует")
        return errors, 0
    operation_ids, count = set(), 0
    for path, item in paths.items():
        if not path.startswith("/"):
            errors.append(f"{path}: путь должен начинаться с '/'")
        declared_path_params = set(re.findall(r"\{(\w+)\}", path))
        for method, op in item.items():
            if method not in METHODS:
                continue
            count += 1
            where = f"{method.upper()} {path}"
            if not op.get("responses"):
                errors.append(f"{where}: нет responses")
            op_id = op.get("operationId")
            if not op_id:
                errors.append(f"{where}: нет operationId")
            elif op_id in operation_ids:
                errors.append(f"{where}: operationId '{op_id}' повторяется")
            operation_ids.add(op_id)
            params = [p for p in op.get("parameters", []) if "$ref" not in p]
            have = {p["name"] for p in params if p.get("in") == "path"}
            if have != declared_path_params:
                errors.append(f"{where}: path-параметры {sorted(declared_path_params)} не совпадают с объявленными {sorted(have)}")
            for p in params:
                if p.get("in") == "path" and p.get("required") is not True:
                    errors.append(f"{where}: path-параметр '{p['name']}' должен быть required: true")
    if count < 4:
        errors.append(f"операций {count}, требуется не менее 4")
    components = (spec.get("components") or {}).get("schemas")
    if not components:
        errors.append("components.schemas пуст")
    for ref in set(iter_refs(spec)):
        if resolve(spec, ref) is None:
            errors.append(f"неразрешимая ссылка {ref}")
    return errors, count


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "openapi.yaml")
    problems, ops = validate(load(target))
    if problems:
        print("INVALID:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print(f"OK: {target.name} — {ops} операций, структура корректна")
