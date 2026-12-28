from datetime import date
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

TASK_PREFIX = "[TASK] "
DONE_PREFIX = "[DONE] "
URGENT_PREFIX = "[URGENT] "


def get_all_notes():
    with open("notes.txt", "r", encoding="utf-8") as file:
        content = file.read()

    notes = []
    index = 0
    for raw in content.split("---"):
        raw = raw.strip()
        if not raw:
            continue

        kind = "note"
        done = False
        urgent = False

        if raw.startswith(URGENT_PREFIX):
            urgent = True
            raw = raw[len(URGENT_PREFIX) :]

        if raw.startswith(DONE_PREFIX):
            kind = "task"
            done = True
            raw = raw[len(DONE_PREFIX) :]
        elif raw.startswith(TASK_PREFIX):
            kind = "task"
            raw = raw[len(TASK_PREFIX) :]

        if "|" in raw:
            note_date, note_text = raw.split("|", 1)
            notes.append(
                {
                    "id": index,
                    "date": note_date.strip(),
                    "text": note_text.strip(),
                    "kind": kind,
                    "done": done,
                    "urgent": urgent,
                }
            )
        else:
            notes.append(
                {
                    "id": index,
                    "date": "",
                    "text": raw,
                    "kind": kind,
                    "done": done,
                    "urgent": urgent,
                }
            )
        index = index + 1
    return notes


def write_all_notes(notes):
    with open("notes.txt", "w", encoding="utf-8") as file:
        for n in notes:
            prefix = ""
            if n.get("urgent", False):
                prefix += URGENT_PREFIX
            if n["kind"] == "task":
                prefix += DONE_PREFIX if n["done"] else TASK_PREFIX
            if n["date"]:
                line = prefix + n["date"] + "|" + n["text"]
            else:
                line = prefix + n["text"]
            file.write("---\n")
            file.write(line + "\n")


@app.route("/")
def index():
    search_word = request.args.get("search", "").lower()
    all_notes = get_all_notes()

    if search_word:
        found = [n for n in all_notes if search_word in n["text"].lower()]
        found = sorted(found, key=lambda n: not n.get("urgent", False))
    else:
        found = [n for n in all_notes if n["kind"] == "task" and n.get("urgent", False)]

    return render_template(
        "index.html",
        notes=found,
        search_word=search_word,
        mode="main",
        show_add=None,
    )


@app.route("/tasks")
def tasks_page():
    search_word = request.args.get("search", "").lower()
    all_notes = get_all_notes()

    found = [n for n in all_notes if n["kind"] == "task"]
    if search_word:
        found = [n for n in found if search_word in n["text"].lower()]
    found = sorted(found, key=lambda n: not n.get("urgent", False))

    return render_template(
        "index.html",
        notes=found,
        search_word=search_word,
        mode="tasks",
        show_add="task",
    )


@app.route("/notes")
def notes_page():
    search_word = request.args.get("search", "").lower()
    all_notes = get_all_notes()

    found = [n for n in all_notes if n["kind"] == "note"]
    if search_word:
        found = [n for n in found if search_word in n["text"].lower()]

    return render_template(
        "index.html",
        notes=found,
        search_word=search_word,
        mode="notes",
        show_add="note",
    )


@app.route("/add", methods=["GET", "POST"])
def add_note():
    if request.method == "POST":
        new_note = request.form["note_text"].strip()
        kind = request.form.get("note_type", "note")
        urgent = request.form.get("urgent") == "1" and kind == "task"

        if new_note:  # дата записей#
            today = date.today().strftime("%d/%m/%Y")
            prefix = ""
            if urgent:
                prefix += URGENT_PREFIX
            if kind == "task":
                prefix += TASK_PREFIX

            with open("notes.txt", "a", encoding="utf-8") as file:
                file.write("---\n")
                file.write(prefix + today + "|" + new_note + "\n")

        if kind == "task":
            return redirect(url_for("tasks_page"))
        return redirect(url_for("notes_page"))

    default_type = request.args.get("type", "note")
    return render_template("add_note.html", default_type=default_type)


@app.route("/delete/<int:note_id>")
def delete_note(note_id):
    notes = get_all_notes()
    notes = [n for n in notes if n["id"] != note_id]
    write_all_notes(notes)
    next_url = request.args.get("next", "/")
    if not next_url.startswith("/"):
        next_url = "/"
    return redirect(next_url)


@app.route("/toggle/<int:note_id>")
def toggle_note(note_id):
    notes = get_all_notes()
    for n in notes:
        if n["id"] == note_id and n["kind"] == "task":
            n["done"] = not n["done"]
            break
    write_all_notes(notes)
    next_url = request.args.get("next", "/")
    if not next_url.startswith("/"):
        next_url = "/"
    return redirect(next_url)


@app.route("/house")
def house_page():
    return render_template("house.html")


if __name__ == "__main__":
    app.run(debug=True)
