from tomlkit import value
import yaml
from json_repair import repair_json
from lxml import etree
from bs4 import BeautifulSoup
import sys
import json
import shutil
from pathlib import Path

# ---------- TASK IMPLEMENTATIONS ----------

def copy_file(source, destination, file_type):
    shutil.copy2(source, destination)


def format_file(source, destination, file_type):
    formatter = FORMATTERS.get(file_type)

    if formatter is None:
        raise ValueError(f"No formatter available for {file_type}.")

    formatter(source, destination, file_type)

def format_json(source, destination, file_type):
    with open(source, "r", encoding="utf-8") as file:
        data = json.load(file)

    with open(destination, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def format_yaml(source, destination, file_type):
    with open(source, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    with open(destination, "w", encoding="utf-8") as file:
        yaml.safe_dump(
            data,
            file,
            indent=4,
            allow_unicode=True,
            sort_keys=False
        )


def format_html(source, destination, file_type):
    with open(source, "r", encoding="utf-8") as file:
        content = file.read()

    soup = BeautifulSoup(content, "html.parser")

    with open(destination, "w", encoding="utf-8") as file:
        file.write(soup.prettify())


def repair_json_file(source, destination, file_type):
    with open(source, "r", encoding="utf-8") as file:
        content = file.read()

    repaired = repair_json(
        content,
        ensure_ascii=False,
        indent=4
    )

    # Verify that the repaired result is valid JSON.
    data = json.loads(repaired)

    with open(destination, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def repair_html(source, destination, file_type):
    with open(source, "r", encoding="utf-8") as file:
        content = file.read()

    parser = etree.HTMLParser(
        recover=True,
        no_network=True
    )

    root = etree.fromstring(content.encode("utf-8"), parser)

    if root is None:
        raise ValueError("HTML recovery failed.")

    repaired = etree.tostring(
        root,
        pretty_print=True,
        method="html",
        encoding="unicode"
    )

    with open(destination, "w", encoding="utf-8") as file:
        file.write(repaired)


def repair_file(source, destination, file_type):
    repairer = REPAIRERS.get(file_type)

    if repairer is None:
        raise ValueError(f"No repair available for {file_type}.")

    repairer(source, destination, file_type)



# ---------- REGISTRIES ----------

TASKS = {
    "copy": copy_file,
    "format": format_file,
    "repair": repair_file,
}

FILE_TYPES = {
    "txt": {
        "copy",
    },
    "json": {
        "copy", "format", "repair"
    },
    "yaml": {
        "copy", "format"
    },
    "yml": {
        "copy", "format"
    },
    "html": {
        "copy", "format", "repair"
    },
}

FORMATTERS = {
    "json": format_json,
    "yaml": format_yaml,
    "yml": format_yaml,
    "html": format_html,
}

REPAIRERS = {
    "json": repair_json_file,
    "html": repair_html,
}

# ---------- INSTRUCTION READER ----------

def read_instructions(td_file):
    instructions = {}

    with td_file.open("r", encoding="utf-8") as file:
        for line in file:
            if ":" not in line:
                continue

            key, value = line.split(":", 1)
            key = key.strip().lower()
            instructions[key] = value.strip()

    return instructions

def read_sequential_instructions(td_file):
    instructions = {"tasks": [], "file": None, "new_files": []}

    with td_file.open("r", encoding="utf-8") as file:
        for line in file:
            if ":" not in line:
                continue

            key, value = line.split(":", 1)
            key = key.strip().lower()
            value = value.strip()

            if key == "task":
                instructions["tasks"] = [
                    task.strip().lower()
                    for task in value.split(",")
                    if task.strip()
                ]
            elif key == "file":
                instructions["file"] = value
            elif key == "new_file":
                instructions["new_files"].append(value)

    return instructions


def is_batch_file(td_file):
    # A file using [ ] brackets is a batch file; otherwise it is the old
    # single-file format.
    with td_file.open("r", encoding="utf-8") as file:
        return any(line.strip().startswith("[") for line in file)



def read_batch(td_file):
    # Returns:
    # ("error", message)
    # ("job", task, file, new_file)
    # ("sequence", tasks, file, new_files)

    items = []
    tasks = None
    in_block = False
    skip_block = False
    pending_file = None
    pending_outputs = []

    with td_file.open("r", encoding="utf-8") as file:
        lines = [line.strip() for line in file]

    for line in lines:
        if line in ("", ","):
            continue

        if line.startswith("["):
            if in_block:
                items.append(("error", "A '[' was opened before the previous "
                                       "block was closed with ']'."))
            
            in_block = True
            pending_file = None
            pending_outputs = []

            if not tasks:
                items.append(("error", "Found a [ ] block with no 'task' "
                                       "above it. Skipping that block."))
                skip_block = True
            else:
                unknown = [task for task in tasks if task not in TASKS]

                if unknown:
                    items.append(("error", f"Unknown task(s): "
                                           f"{', '.join(unknown)}. "
                                           f"Skipping all files in that block."))
                    skip_block = True
                else:
                    skip_block = False

            continue

        if line.rstrip(",").strip() == "]":
            if not in_block:
                items.append(("error", "Found a ']' without a matching '['."))

            elif pending_file is not None and not skip_block:
                items.append(("error", f"'{pending_file}' has an incomplete "
                                       f"sequence: expected {len(tasks)} "
                                       f"'new_file' entries, got "
                                       f"{len(pending_outputs)}."))

            in_block = False
            pending_file = None
            pending_outputs = []
            skip_block = False
            tasks = None
            continue

        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()

        if key == "task":
            if in_block:
                items.append(("error", "A 'task' line was found inside "
                                       "[ ] brackets, so it was ignored."))
            else:
                tasks = [
                    task.strip().lower()
                    for task in value.split(",")
                    if task.strip()
                ]

        elif key == "file":
            if not in_block:
                items.append(("error", f"'{value}' is outside [ ] brackets. "
                                       f"Use brackets when there is more than "
                                       f"one file or task."))

            elif not skip_block:
                if pending_file is not None:
                    items.append(("error", f"'{pending_file}' has an incomplete "
                                           f"sequence: expected {len(tasks)} "
                                           f"'new_file' entries, got "
                                           f"{len(pending_outputs)}."))

                pending_file = value
                pending_outputs = []

        elif key == "new_file":
            if not in_block:
                items.append(("error", f"'new_file: {value}' is outside "
                                       "[ ] brackets, so it was ignored."))

            elif not skip_block:
                if pending_file is None:
                    items.append(("error", f"'new_file: {value}' has no "
                                           f"'file' before it, so it was skipped."))

                else:
                    pending_outputs.append(value)

                    if len(pending_outputs) == len(tasks):
                        if len(tasks) == 1:
                            items.append(("job", tasks[0],
                                          pending_file, pending_outputs[0]))
                        else:
                            items.append(("sequence", tasks,
                                          pending_file, pending_outputs))

                        pending_file = None
                        pending_outputs = []

                    elif len(pending_outputs) > len(tasks):
                        items.append(("error", "Too many 'new_file' entries "
                                               "for the specified tasks."))

                        pending_file = None
                        pending_outputs = []

    if in_block:
        items.append(("error", "A '[' was never closed with a ']'."))

        if pending_file is not None and not skip_block:
            items.append(("error", f"'{pending_file}' has an incomplete "
                                   f"sequence: expected {len(tasks)} "
                                   f"'new_file' entries, got "
                                   f"{len(pending_outputs)}."))

    return items

# ---------- EXECUTION ----------

def run_job(task, source, destination):
    file_type = source.suffix.lstrip(".").lower()

    if file_type not in FILE_TYPES:
        raise ValueError(f"Unknown file type: {file_type}")

    if task not in TASKS:
        raise ValueError(f"Unknown task: {task}")

    if task not in FILE_TYPES[file_type]:
        raise ValueError(
            f"Task '{task}' is not supported for '{file_type}'."
        )

    if not source.is_absolute():
     source = Path.cwd() / source

    if not destination.is_absolute():
     destination = Path.cwd() / destination

    if not source.is_file():
        raise FileNotFoundError(f"Source file not found: {source}")

    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination cannot be the same file.")

    if destination.exists():
        raise FileExistsError(
            f"Destination already exists: {destination}"
        )

    destination.parent.mkdir(parents=True, exist_ok=True)

    TASKS[task](source, destination, file_type)

    print(f"Success: {task} completed.")
    print(f"Output: {destination}")



def run_batch(td_file):
    items = read_batch(td_file)

    if not items:
        print("Error: No tasks were found in the Type Down file.")
        return

    for item in items:
        if item[0] == "error":
            print(f"Error: {item[1]}")
            continue

        try:
            if item[0] == "job":
                _, task, file, new_file = item

                run_job(task, Path(file), Path(new_file))

            elif item[0] == "sequence":
                _, tasks, file, new_files = item

                run_sequence({
                    "tasks": tasks,
                    "file": file,
                    "new_files": new_files
                })

        except (ValueError, OSError, yaml.YAMLError) as error:
            print(f"Error: {error}")

def run_sequence(instructions):
    tasks = instructions["tasks"]
    source = instructions["file"]
    new_files = instructions["new_files"]

    if not tasks:
        raise ValueError("No tasks were provided.")
    if source is None:
        raise ValueError("No starting 'file' was provided.")
    if len(tasks) != len(new_files):
        raise ValueError(
            f"Sequential tasks require one 'new_file' per task "
            f"({len(tasks)} tasks, {len(new_files)} new_files)."
        )

    for task, new_file in zip(tasks, new_files):
        run_job(task, Path(source), Path(new_file))
        source = new_file


def main():
    if len(sys.argv) < 2:
        print("Error: No Type Down file provided.")
        return

    td_file = Path(sys.argv[1]).resolve()

    if not td_file.is_file():
        print(f"Error: Type Down file not found: {td_file}")
        return

    try:
        if is_batch_file(td_file):
            run_batch(td_file)
        else:
            instructions = read_instructions(td_file)

            if "," in instructions.get("task", ""):
                run_sequence(read_sequential_instructions(td_file))
            else:
                run_job(
                    instructions["task"].lower(),
                    Path(instructions["file"]),
                    Path(instructions["new_file"])
                )

    except (KeyError, ValueError, OSError, yaml.YAMLError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()