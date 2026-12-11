"""A small JSON Schema checker, standard library only.

The schemas in ../schemas are ordinary JSON Schema (draft 2020-12), so any
JSON Schema tool can read them. This module checks the subset of keywords
those schemas use, and turns each problem into a plain-English message.

It refuses a schema that uses a keyword it does not know, so a schema can't
quietly ask for a check that never runs.
"""

import json
import re

SUPPORTED = {
    # structure
    "$ref", "$defs", "type", "enum", "const",
    "properties", "required", "additionalProperties", "propertyNames",
    "items", "minItems", "maxItems", "uniqueItems",
    "allOf", "anyOf", "oneOf", "not", "if", "then", "else",
    # values
    "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum",
    "minLength", "maxLength", "pattern", "format",
}
ANNOTATIONS = {
    "$schema", "$id", "$comment", "title", "description", "examples",
    "default", "deprecated", "readOnly", "writeOnly",
}

_DATE_TIME = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
)
_UUID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)
FORMATS = {
    "date-time": (_DATE_TIME, "a date and time like 2027-10-04T07:12:03Z"),
    "uuid": (_UUID, "a lower-case UUID like 6f1c9e2a-6a7b-4d0e-9a51-2b3c0d1e4f55"),
}

TYPE_WORDS = {
    "object": "an object ({...})",
    "array": "a list ([...])",
    "string": "text",
    "integer": "a whole number",
    "number": "a number",
    "boolean": "true or false",
    "null": "null",
}


class SchemaError(Exception):
    """The schema itself uses something this checker does not support."""


def check_schema_keywords(schema, where="schema"):
    """Raise SchemaError if the schema uses a keyword we don't check."""
    if isinstance(schema, bool):
        return
    if not isinstance(schema, dict):
        raise SchemaError(f"{where}: a schema must be an object or true/false")
    for key, value in schema.items():
        if key in ANNOTATIONS or key.startswith("x-"):
            continue
        if key not in SUPPORTED:
            raise SchemaError(f"{where}: keyword '{key}' is not supported")
        if key in ("properties", "$defs"):
            for name, sub in value.items():
                check_schema_keywords(sub, f"{where}.{key}.{name}")
        elif key in ("allOf", "anyOf", "oneOf"):
            for i, sub in enumerate(value):
                check_schema_keywords(sub, f"{where}.{key}[{i}]")
        elif key in ("items", "additionalProperties", "propertyNames",
                     "not", "if", "then", "else"):
            check_schema_keywords(value, f"{where}.{key}")
        elif key == "format" and value not in FORMATS:
            raise SchemaError(f"{where}: format '{value}' is not supported")


def _is_type(value, name):
    if name == "null":
        return value is None
    if name == "boolean":
        return isinstance(value, bool)
    if name == "integer":
        if isinstance(value, bool):
            return False
        return isinstance(value, int) or (isinstance(value, float) and value.is_integer())
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "string":
        return isinstance(value, str)
    if name == "array":
        return isinstance(value, list)
    if name == "object":
        return isinstance(value, dict)
    raise SchemaError(f"unknown type '{name}'")


def _show(value):
    if isinstance(value, str):
        text = f"'{value}'"
    else:
        try:
            text = json.dumps(value, ensure_ascii=False)
        except (TypeError, ValueError):
            text = repr(value)
    return text if len(text) <= 60 else text[:57] + "..."


def _join_path(path, key):
    if isinstance(key, int):
        return f"{path}[{key}]"
    return f"{path}.{key}" if path else str(key)


class Validator:
    def __init__(self, schema):
        check_schema_keywords(schema)
        self.root = schema

    def errors(self, instance, path=""):
        """Return a list of (path, message) for everything wrong."""
        out = []
        self._check(self.root, instance, path, out)
        return out

    def is_valid(self, schema, instance):
        out = []
        self._check(schema, instance, "", out)
        return not out

    def _resolve(self, ref):
        if not ref.startswith("#/"):
            raise SchemaError(f"only local $ref is supported, not '{ref}'")
        node = self.root
        for part in ref[2:].split("/"):
            node = node[part]
        return node

    def _check(self, schema, value, path, out):
        if schema is True:
            return
        if schema is False:
            out.append((path, "is not allowed here"))
            return
        if "$ref" in schema:
            self._check(self._resolve(schema["$ref"]), value, path, out)

        if "type" in schema:
            types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(_is_type(value, t) for t in types):
                want = " or ".join(TYPE_WORDS[t] for t in types)
                out.append((path, f"should be {want} (found {_show(value)})"))
                return  # other checks would only add noise

        if "const" in schema and value != schema["const"]:
            out.append((path, f"should be {_show(schema['const'])} (found {_show(value)})"))
        if "enum" in schema and value not in schema["enum"]:
            choices = ", ".join(str(c) for c in schema["enum"])
            out.append((path, f"should be one of: {choices} (found {_show(value)})"))

        if isinstance(value, str):
            self._check_string(schema, value, path, out)
        if _is_type(value, "number"):
            self._check_number(schema, value, path, out)
        if isinstance(value, dict):
            self._check_object(schema, value, path, out)
        if isinstance(value, list):
            self._check_array(schema, value, path, out)

        for sub in schema.get("allOf", []):
            self._check(sub, value, path, out)
        if "anyOf" in schema and not any(self.is_valid(s, value) for s in schema["anyOf"]):
            out.append((path, self._choice_message(schema, value)))
        if "oneOf" in schema:
            hits = sum(self.is_valid(s, value) for s in schema["oneOf"])
            if hits != 1:
                out.append((path, self._choice_message(schema, value)))
        if "not" in schema and self.is_valid(schema["not"], value):
            out.append((path, "has a value that is not allowed here"))
        if "if" in schema:
            branch = "then" if self.is_valid(schema["if"], value) else "else"
            if branch in schema:
                self._check(schema[branch], value, path, out)

    def _choice_message(self, schema, value):
        hint = schema.get("description")
        return f"does not fit any allowed form ({hint})" if hint else \
            f"does not fit any allowed form (found {_show(value)})"

    def _check_string(self, schema, value, path, out):
        if "minLength" in schema and len(value) < schema["minLength"]:
            out.append((path, "should not be empty" if schema["minLength"] == 1
                        else f"should be at least {schema['minLength']} characters"))
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            out.append((path, f"should be at most {schema['maxLength']} characters"))
        if "pattern" in schema and not re.search(schema["pattern"], value):
            example = schema.get("examples", [None])[0]
            if example is not None:
                out.append((path, f"should look like '{example}' (found {_show(value)})"))
            else:
                out.append((path, f"has the wrong form (found {_show(value)}; "
                                  f"pattern {schema['pattern']})"))
        if "format" in schema:
            regex, words = FORMATS[schema["format"]]
            if not regex.match(value):
                out.append((path, f"should be {words} (found {_show(value)})"))

    def _check_number(self, schema, value, path, out):
        if "minimum" in schema and value < schema["minimum"]:
            out.append((path, f"should be {schema['minimum']} or more (found {value})"))
        if "maximum" in schema and value > schema["maximum"]:
            out.append((path, f"should be {schema['maximum']} or less (found {value})"))
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            out.append((path, f"should be more than {schema['exclusiveMinimum']} (found {value})"))
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            out.append((path, f"should be less than {schema['exclusiveMaximum']} (found {value})"))

    def _check_object(self, schema, value, path, out):
        for name in schema.get("required", []):
            if name not in value:
                out.append((_join_path(path, name), "is missing"))
        props = schema.get("properties", {})
        for name, sub in props.items():
            if name in value:
                self._check(sub, value[name], _join_path(path, name), out)
        extra = schema.get("additionalProperties", True)
        for name in value:
            if name in props:
                continue
            if extra is False:
                out.append((_join_path(path, name), "is not a known field (check the spelling)"))
            elif isinstance(extra, dict):
                self._check(extra, value[name], _join_path(path, name), out)
        if "propertyNames" in schema:
            for name in value:
                sub = []
                self._check(schema["propertyNames"], name, "", sub)
                for _, msg in sub:
                    out.append((_join_path(path, name), f"name {msg}"))

    def _check_array(self, schema, value, path, out):
        if "minItems" in schema and len(value) < schema["minItems"]:
            out.append((path, "should not be empty" if schema["minItems"] == 1
                        else f"should have at least {schema['minItems']} items (has {len(value)})"))
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            out.append((path, f"should have at most {schema['maxItems']} items (has {len(value)})"))
        if schema.get("uniqueItems"):
            seen = []
            for i, item in enumerate(value):
                if item in seen:
                    out.append((_join_path(path, i), f"repeats an earlier item ({_show(item)})"))
                else:
                    seen.append(item)
        if "items" in schema:
            for i, item in enumerate(value):
                self._check(schema["items"], item, _join_path(path, i), out)
