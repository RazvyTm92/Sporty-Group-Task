# DECISIONS.md

## 1. Which configuration sources did you support and why? What did you exclude?

I supported two configuration sources: 
- a JSON configuration file 
- environment variables

JSON was chosen because it is simple, widely used, and supported
natively in Python without additional dependencies.

Environment variables were included because they are commonly used to
override configuration at runtime, especially in containerized
environments.

I excluded other possible sources such as YAML files, remote
configuration services, or databases in order to keep the implementation
focused and dependency-free. These sources would be reasonable additions
in a larger system but were not necessary to demonstrate the core
behavior of configuration resolution.

------------------------------------------------------------------------

## 2. What are your precedence rules and why? What alternatives did you consider?

Environment variables override values from the configuration file.

This rule is commonly used in deployment environments because it allows
configuration to be overridden at runtime without modifying the base
configuration file.

An alternative would be to give the configuration file higher priority
or to introduce multiple priority layers (for example: defaults → file →
environment → CLI arguments). For this task I kept the model simple and
implemented a two-level precedence rule.

------------------------------------------------------------------------

## 3. How do you define "conflict"? Give one example that is a conflict and one that is not.

A conflict is defined as a configuration key that exists in both
environments but contains different values.

Example conflict:

staging.json db.host = staging-db

production.json db.host = prod-db

Example that is not a conflict:

staging.json db.host = staging-db

production.json (no db.host defined)

In this case the key only exists in one environment, so it is treated as
a difference rather than a conflict.

------------------------------------------------------------------------

## 4. How do you handle source failures? Fail entirely or proceed partially? Why?

If the main configuration file cannot be loaded (for example because it
is missing or contains invalid JSON), the program exits with an error.

The file configuration is treated as the primary source, so execution
cannot continue without it.

Environment variables are optional. If no relevant variables are found,
the program continues using only the file configuration.

------------------------------------------------------------------------

## 5. What did you skip or simplify? What would you improve with 10 more hours?

To keep the implementation focused, several things were simplified:

-   environment variables are parsed as strings and no type conversion
    is performed
-   configuration schema validation is not implemented
-   only JSON configuration files are supported
-   the diff output is intentionally simple

With more time I would likely add:

-   configuration schema validation
-   YAML configuration support
-   better type handling for environment variables
-   more structured diff output
-   support for additional configuration sources (for example remote
    configuration APIs)
