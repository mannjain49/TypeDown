# TypeDown 

## Introduction

Have you ever made the stupidest mistake of trying to fix a JSON or copying some HTML text from somewhere but having no idea about its structure because apparently, one line was the limit, so the system returned the longest line? 😭🤬

Or simply having a YAML file that you want to copy and distribute to your team separately in less than one click because you're scrolling kittens with the clicks? 😸👍

And especially when you use AI to repair or format your JSON files. Yeah, I know how it feels to use an Opus-level model for local-model-level tasks at this point. 👆 Even JSON wants to fix itself. ☠️😭

Wait, wait, what? JSON can be fixed and formatted by Python? How did I not know that before?

And that's how I had this idea... 😭🙏🤫

And that's why TypeDown exists. A small Python tool that lets you describe file-processing tasks in a simple instruction file and execute them through one command.

No unnecessary AI tokens were harmed in the making of this project. 🐈

## How does this thing work?

Remember, TypeDown was originally an idea from a time when I wasn't familiar with Terminal Vibes™️. Nowadays, I have developed a mild phobia of that word. 😭

The architecture is pretty simple:

1. Create a file called `kittens.td`.
2. Write your instructions in plain English-style syntax. No Python code required.
3. Open your terminal.
4. Run:

```bash
td kittens.td
```

That's it. TypeDown reads your instructions and uses existing formatters, copy operations, and repairers to process your files.

Unlike the kitten you're watching alongside this README, TypeDown actually wants to get some work done.

**JUST STAWPPP AND FOCUS!!** 😭

### Installation 🐈

Don't worry, you don't need to download the entire repository manually.

If you have Python, pip, and Git installed, simply run:

```powershell
py -m pip install git+https://github.com/mannjain49/TypeDown.git
```

Once installed, you can summon TypeDown using:

Congratulations. Your terminal now has another kitten. 😸

### The mysterious `.td` file

A `.td` file contains instructions that TypeDown follows.

#### `task:`

Defines what operation TypeDown should perform.

```text
task: Copy
```

Available tasks:

- Copy
- Format
- Repair

You can specify multiple tasks using commas when you want multiple operations to be performed.

```text
task: Copy, Format, Repair
```

Don't put commas between words in a single task. `Copy` is a task, but if you want to perform multiple tasks in a sequence, like first repairing a JSON, then formatting it, and finally copying it four times, you can write:

```text
task: repair, format, copy, copy, copy, copy
```

#### `file:`

Specifies the location of your original file.

```text
file: Downloads/kittens.json
```

**IMPORTANT:** File paths depend on the working directory used by your executor. If your executor is already looking inside the Downloads folder, you don't need to write `Downloads/` again.

Otherwise, you'll get something like:

`Downloads/Downloads/kittens.json`

And nobody wants that. 😭

#### `new_file:`

Specifies where the processed output should be saved.

```text
new_file: Downloads/CuteKittens.json
```

This keeps your original file safe instead of overwriting it.

You can specify multiple `new_file` entries when using multiple processing stages.

### Processing multiple batches

Want to copy one file, repair another, and format a third?

You can organize your instructions into separate batches.

For example:

```text
task: copy
[
file: Kittens.json
new_file: CuteKittens.json
],

task: repair
[
file: BrokenKittens.html
new_file: FixedKittens.html
]
```

Each batch has its own task and files.

This way, you can process different files using different operations without creating separate `.td` files for everything.

**PLEASE 🙏** Don't be a lazy ass like me. Write the correct file locations if you want this thing to work. ☠️😭

## What can TypeDown actually do?

Currently, TypeDown supports three operations:

- `copy` – Copy files without modifying the original.
- `format` – Format supported file types.
- `repair` – Attempt to repair supported files.

### Supported file types

| File type | Copy | Format | Repair |
|---|---|---|---|
| JSON | ✅ | ✅ | ✅ |
| HTML | ✅ | ✅ | ✅ |
| YAML | ✅ | ✅ | ❌ |

**A small technical note:** You can extend the file registry in the source code to support additional file types for copying. However, adding a file type to the registry doesn't automatically give it formatting or repair capabilities.

For example, Python files aren't officially supported yet. You can extend copying support yourself, but don't expect TypeDown to magically understand how to repair them. ☠️

## Limitations (Yes, it has problems)

This all looks revolutionary from the front, but behind the screen, it's still a kitten meowing on Reels.

Okay, stop the cringe. 🤣

TypeDown is primarily designed around its repair functionality, but that doesn't mean its repairers are flawless.

### JSON Repair

When JSON contains too many errors, TypeDown can make incorrect repairs.

Multiple possible interpretations can make it difficult to determine what the original structure was supposed to be.

### HTML Repair

HTML repair has its own problems.

Sometimes, the repairer can become biased towards an existing mistake and treat it as the correct structure.

For example, imagine:

```html
<buon></button>
```

Instead of recognizing that `buon` is probably a typo, the repairer might decide that `buon` is correct and change the closing tag instead.

Result:

```html
<boun></boun>
```

Congratulations. We repaired the error by creating a different one. 😭☠️

### Limited File Support

Currently, formatting support is limited to JSON, HTML, and YAML.

Repair is currently available only for JSON and HTML.

There are plenty of other file types I'd like to support eventually.

### No Interactive Error Resolution (Yet)

One feature I really wanted was an interactive error-resolution system.

Instead of guessing what to do when multiple interpretations are possible, TypeDown could:

1. Detect the ambiguous situation.
2. Ask the user which interpretation is correct.
3. Apply that decision to other similar situations.

Unfortunately, V0.1 uses existing infrastructure, and I haven't implemented this functionality yet.

For now, TypeDown can still make incorrect decisions without asking you.

**Please review repaired files before using them in important projects.**

## Roadmap 🚀

You know, TypeDown is actually a pretty old idea of mine. And as you can see, we're literally creating files to do work that Python can already do.

But TypeDown is supposed to make these things WAY less painful.

### V0.1.1 – CLI Workflow

Yesterday, I had a thought: Why are we creating a separate file just to execute three lines of instructions?

We already type:

```bash
td file_name.td
```

in the terminal. So why can't we just write those instructions directly into the terminal instead of creating another file and fixing two different file-location bugs every time? 😭

That's what I want to introduce in V0.1.1: a CLI workflow that lets you execute TypeDown instructions directly.

### Future – Natural Language Repair

Here's where things get interesting.

JSON repair was relatively straightforward because existing tools were already available.

But what if TypeDown could also fix grammatical errors in actual human languages, like English?

And then I had another idea...

### The `.pure` format

Imagine a file called `funny.pure`.

The idea is to capture your natural writing style, including your comedic expressions and the way you communicate.

You could provide AI-generated text alongside your `.pure` file, and the system could transform that text to sound more like your own writing.

Is it technically feasible? I'm not entirely sure yet.

For now, it's an idea rather than a committed feature. But it's something I'd love to explore.

Basically, making AI sound less like AI. ☠️

## Contributions 

If you watch kitten videos, which basically everyone does, including aliens at this point ☠️🤣😸, then you CAN contribute!

You can submit:

- Pull Requests (PRs)
- Issues
- Bug reports
- Feature suggestions
- Code-related improvements

Feel free to report bugs or suggest features. I'll review them and try to respond with an explanation of my decision.

And if you're particularly lucky, you might even receive two extra kitten emojis from me. 😸😸☠️👍

**One restriction:** The README remains reserved for kitten examples. Don't touch my kittens. 🤗

## License 📜

Currently, TypeDown uses ARR (All Rights Reserved).

However, I'm working on my own licensing system called CSL (Community Support License).

The intention behind CSL is to be considerably more permissive while retaining some specific rights and conditions.

It's still being developed, so for now, ARR remains the project's license.

Maybe one day you'll see TypeDown under CSL. 😸