"""Offline validation for the part-params schema."""
import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parent / "schema" / "schema-example.json"


@dataclass(frozen=True)
class Error:
    code: str
    path: str
    constraint: str
    expected: object
    actual: object


@dataclass
class Report:
    errors: list[Error]
    strict_params: list[str]
    flexible_params: list[str]


def _dimensions(params, schema, errors):
    definitions = schema["paramDefinitions"]
    numbers = {}
    for name in schema["requiredParams"]:
        if name not in params:
            errors.append(Error("missing-required", f"$.params.{name}",
                                "requiredParams", definitions[name]["type"], "<missing>"))

    for name, value in params.items():
        path = f"$.params.{name}"
        if name not in definitions:
            errors.append(Error("unknown-key", path, "paramDefinitions", list(definitions), name))
            continue
        spec = definitions[name]
        if type(value) not in (int, float) or (isinstance(value, float) and not math.isfinite(value)):
            errors.append(Error("type-mismatch", path, "finite number", spec["type"], value))
            continue
        numbers[name] = value
        if value < 0 or (spec["positive"] and value == 0):
            errors.append(Error("non-positive", path, "positive" if spec["positive"] else "nonnegative",
                                "> 0" if spec["positive"] else ">= 0", value))
        elif "min" in spec and value < spec["min"]:
            errors.append(Error("value-out-of-range", path, ">= min", spec["min"], value))
        elif "max" in spec and value > spec["max"]:
            errors.append(Error("value-out-of-range", path, "<= max", spec["max"], value))
    return numbers


def _mutual_errors(p, schema):
    # Only evaluate rules whose operands are present and numeric.
    for rule in schema["mutualConstraints"]:
        code = rule["id"]
        match code:
            case "hole-diameter-exceeds-outline":
                if not {"width", "depth", "hole_d"} <= p.keys():
                    continue
                name = "hole_d"
                limit = min(p["width"], p["depth"])
                actual = p[name]
                valid = actual < limit
            case "hole-position-out-of-outline":
                if not {"hole_inset", "hole_d", "width"} <= p.keys():
                    continue
                name = "hole_inset"
                limit = p["width"]
                actual = 2 * p[name] + p["hole_d"]
                valid = actual < limit
            case "fillet-too-large":
                if not {"fillet_r", "thick", "width", "depth"} <= p.keys():
                    continue
                name = "fillet_r"
                limit = min(p["thick"], min(p["width"], p["depth"]) / 2)
                actual = p[name]
                valid = actual <= limit
            case "wall-thickness-below-minimum":
                if "thick" not in p:
                    continue
                name = "thick"
                limit = schema["thresholds"]["minWallThickness"]
                actual = p[name]
                valid = actual >= limit
            case _:
                raise ValueError(f"Unsupported constraint: {code}")
        if not valid:
            yield Error(code, f"$.params.{name}", rule["rule"], limit, actual)


def validate(data, schema=None):
    """Validate decoded JSON using the bundled schema or a supplied schema dict."""
    if schema is None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return Report([Error("type-mismatch", "$", "root", "object", data)], [], [])

    errors = []
    allowed = ("schema", "schemaVersion", "units", "params", "strictParams")
    for key in data:
        if key not in allowed:
            errors.append(Error("unknown-key", f"$.{key}", "root keys", allowed, key))
    for key in ("schema", "schemaVersion", "units"):
        expected = schema[key]
        if key not in data:
            code = "unit-missing" if key == "units" else "missing-required"
            errors.append(Error(code, f"$.{key}", "required", expected, "<missing>"))
        elif data[key] != expected:
            code = "invalid-unit" if key == "units" else "schema-mismatch"
            if not isinstance(data[key], str):
                code = "type-mismatch"
            errors.append(Error(code, f"$.{key}", "==", expected, data[key]))

    params = data.get("params")
    if "params" not in data:
        errors.append(Error("missing-required", "$.params", "required", "object", "<missing>"))
    elif not isinstance(params, dict):
        errors.append(Error("type-mismatch", "$.params", "type", "object", params))
    else:
        numbers = _dimensions(params, schema, errors)
        errors.extend(_mutual_errors(numbers, schema))

    definitions = schema["paramDefinitions"]
    strict = []
    names = data.get("strictParams", [])
    if not isinstance(names, list):
        errors.append(Error("type-mismatch", "$.strictParams", "type", "array", names))
    else:
        for name in names:
            if not isinstance(name, str):
                errors.append(Error("type-mismatch", "$.strictParams", "item type", "string", name))
            elif name not in definitions:
                errors.append(Error("unknown-strict-param", "$.strictParams",
                                    "paramDefinitions", list(definitions), name))
            else:
                strict.append(name)
    flexible = [name for name in definitions if name not in strict]
    return Report(errors, strict, flexible)


def _finite_float(token):
    number = float(token)
    if not math.isfinite(number):
        raise ValueError(f"Non-finite number: {token}")
    return number


def validate_file(path):
    """Read a UTF-8 parameter file and report input errors alongside validation errors."""
    try:
        data = json.loads(
            Path(path).read_text(encoding="utf-8"),
            parse_float=_finite_float, parse_constant=_finite_float,
        )
    except (OSError, ValueError) as exc:
        return Report([Error("input-error", "$", "read", "UTF-8 JSON", str(exc))], [], [])
    return validate(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    report = validate_file(parser.parse_args().file)
    for error in report.errors:
        print(json.dumps(asdict(error), ensure_ascii=False))
    print(json.dumps({"strictParams": report.strict_params, "flexibleParams": report.flexible_params},
                     ensure_ascii=False))
    return int(bool(report.errors))


if __name__ == "__main__":
    raise SystemExit(main())
