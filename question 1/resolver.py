import argparse
import json
import logging
import os
from copy import deepcopy


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


SENSITIVE_KEYS = {"password", "secret", "token", "api_key"}


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error("Configuration file not found: %s", path)
        exit(1)
    except json.JSONDecodeError:
        logging.error("Invalid JSON in configuration file")
        exit(1)


#convert environment variables into a nested configuration structure
def load_env(prefix="APP_"):
    config = {}

    for key, value in os.environ.items():

        if not key.startswith(prefix):
            continue
        key = key[len(prefix):]
        parts = key.lower().split("_")
        current = config
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[parts[-1]] = value
    return config


#recursively merge override configuration values into the base configuration
def merge(base, override):
    result = deepcopy(base)
    for k, v in override.items():
        if (k in result and isinstance(result[k], dict) and isinstance(v, dict)):
            result[k] = merge(result[k], v)
        else:
            result[k] = v
    return result


#hide sensitive values when printing configuration differences
def mask(key, value):
    if key.lower() in SENSITIVE_KEYS:
        return "********"
    return value


#generate a list of configuration differences between two dictionaries
def diff(old, new, path=""):
    changes = []
    keys = set(old) | set(new)
    for key in keys:
        old_v = old.get(key)
        new_v = new.get(key)
        current = f"{path}.{key}" if path else key
        if isinstance(old_v, dict) and isinstance(new_v, dict):
            changes += diff(old_v, new_v, current)
        elif old_v != new_v:
            changes.append(
                (
                    current,
                    mask(key, old_v),
                    mask(key, new_v),
                )
            )
    return changes


#detect keys that exist in both environments but contain different values
def detect_conflicts(a, b, path=""):
    conflicts = []
    keys = set(a) | set(b)
    for key in keys:
        a_val = a.get(key)
        b_val = b.get(key)
        current = f"{path}.{key}" if path else key
        if isinstance(a_val, dict) and isinstance(b_val, dict):
            conflicts += detect_conflicts(a_val, b_val, current)
        elif (a_val is not None and b_val is not None and a_val != b_val):
            conflicts.append(
                (
                    current,
                    mask(key, a_val),
                    mask(key, b_val),
                )
            )
    return conflicts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        required=True,
        help="Base configuration JSON"
    )
    parser.add_argument(
        "--compare",
        help="Second environment config for conflict detection"
    )
    parser.add_argument(
        "--env-prefix",
        default="APP_",
        help="Environment variable prefix"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate changes without applying"
    )
    args = parser.parse_args()
    logging.info("Loading base configuration")
    base = load_json(args.config)
    logging.info("Loading environment variables")
    env = load_env(args.env_prefix)
    merged = merge(base, env)
    changes = diff(base, merged)
    if changes:
        logging.info("Detected %d changes", len(changes))
        for path, old, new in changes:
            print(f"{path}: {old} -> {new}")
    else:
        logging.info("No configuration differences detected")
    if args.compare:
        logging.info("Comparing environments")
        other = load_json(args.compare)
        conflicts = detect_conflicts(base, other)
        if conflicts:
            print("\nConflicts detected:")
            for path, a, b in conflicts:
                print(f"{path}")
                print(f"  A: {a}")
                print(f"  B: {b}")
        else:
            logging.info("No conflicts detected")
    if args.dry_run:
        logging.info("Dry run enabled — no changes applied")
        return
    print("\nFinal merged configuration:")
    print(json.dumps(merged, indent=2))


if __name__ == "__main__":
    main()