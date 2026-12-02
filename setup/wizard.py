#!/usr/bin/env python3
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "50-configuration" / "00-data.typ"
ANSWERS_FILE = ROOT / "50-configuration" / "setup.env"
MAIN_FILE = ROOT / "main.typ"
AI_FILE = ROOT / "03-back" / "02-ai.typ"
README_FILE = ROOT / "README.md"
LOGO_DIR = ROOT / "20-assets" / "01-cover"
FONT_DIR = ROOT / "20-assets" / "00-fonts"
IMAGE_EXTENSIONS = {".svg", ".png", ".jpg", ".jpeg"}
DEFAULT_TEXT_FONT = "Liberation Sans"
DEFAULT_HEADING_FONT = "Liberation Sans"
PREFERRED_FONTS = (
    "Liberation Sans",
    "Liberation Serif",
    "Liberation Mono",
    "Carlito",
    "Caladea",
    "DejaVu Sans",
    "DejaVu Serif",
    "JetBrains Mono",
    "Arial",
    "Times New Roman",
    "Calibri",
    "Cambria",
)
FONT_HINTS = {
    "Liberation Sans": "wie Arial",
    "Liberation Serif": "wie Times New Roman",
    "Liberation Mono": "wie Courier",
    "Carlito": "wie Calibri",
    "Caladea": "wie Cambria",
}

DOCUMENT_TYPES = (
    "Projektarbeit (T1000)",
    "Projektarbeit (T2000)",
    "Projektarbeit (T2000, 1. Teil)",
    "Projektarbeit (T2000, 2. Teil)",
    "Hausarbeit (T3000)",
    "Studienarbeit",
    "Bachelorarbeit",
)

MODELS = (
    {"id": "gemini-31", "label": "Gemini 3.1 Pro/Flash (Google)", "url": "https://gemini.google.com/"},
    {"id": "gemini-4-neon", "label": "Gemini 4 Neon (Google)", "url": "https://gemini.google.com/"},
    {"id": "gemini-4-carbon", "label": "Gemini 4 Carbon (Google)", "url": "https://gemini.google.com/"},
    {
        "id": "copilot",
        "label": "Microsoft Copilot (GPT 5.6, OpenAI)",
        "url": "https://copilot.microsoft.com/",
        "internal_default": True,
    },
    {"id": "gpt-62-astra", "label": "GPT-6.2 Astra (OpenAI)", "url": "https://chatgpt.com/"},
    {"id": "gpt-62-sol", "label": "GPT-6.2 Sol (OpenAI)", "url": "https://chatgpt.com/"},
    {"id": "claude-fable-52", "label": "Claude Fable 5.2 (Anthropic)", "url": "https://claude.ai/"},
    {"id": "claude-opus-55", "label": "Claude Opus 5.5 (Anthropic)", "url": "https://claude.ai/"},
    {"id": "claude-sonnet-55", "label": "Claude Sonnet 5.5 (Anthropic)", "url": "https://claude.ai/"},
    {"id": "grok-47", "label": "Grok 4.7 (xAI)", "url": "https://grok.com/"},
    {"id": "perplexity", "label": "Perplexity (Perplexity AI)", "url": "https://www.perplexity.ai/"},
)

TASKS = (
    ("korrektorat", "Korrektorat", "Prüfung von Rechtschreibung, Grammatik und Interpunktion zur Qualitätssicherung."),
    ("stilistik", "Stilistik", "Vorschläge zur sprachlichen Glättung sowie zur Präzisierung der Formulierungen."),
    ("inspiration", "Inspiration", "Unterstützung bei der Ideenfindung und der strukturellen Gliederung einzelner Abschnitte."),
    ("inhalt", "Inhaltsaufbereitung", "Strukturierung und Analyse von Informationen aus unternehmensinternen Quellen."),
    ("stilistik-intern", "Stilistik", "Sprachliche Überarbeitung und Anpassung von Textteilen mit Bezug zu firmeninternen Daten."),
    ("kontext", "Kontextualisierung", "Unterstützung bei der Integration interner Projektdaten in den wissenschaftlichen Kontext."),
    ("recherche", "Recherche", "Unterstützung bei der Suche und ersten Einordnung öffentlich zugänglicher Quellen. Die inhaltliche Prüfung bleibt eigene Arbeit."),
    ("uebersetzung", "Übersetzung", "Übertragung von Formulierungen zwischen Deutsch und Englisch."),
    ("zusammenfassung", "Zusammenfassung", "Verdichten eigener Notizen und Textentwürfe."),
    ("code", "Code", "Unterstützung bei Entwurf, Erklärung oder Überarbeitung von Quelltext."),
    ("formeln", "Formeln", "Unterstützung bei der Darstellung mathematischer oder technischer Ausdrücke."),
)

TASKS_BY_ID = {task_id: (title, body) for task_id, title, body in TASKS}


def typst_string(value):
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def valid_date(value):
    try:
        parsed = datetime.strptime(value, "%d.%m.%Y")
    except ValueError:
        return False
    return parsed.strftime("%d.%m.%Y") == value


def section_lines(text, section_id):
    pattern = re.compile(rf"//\s*setup:{section_id}\s*$")
    return [line for line in text.splitlines() if pattern.search(line)]


def section_enabled(text, section_id):
    matches = section_lines(text, section_id)
    if len(matches) != 1:
        raise SystemExit(f"main.typ braucht genau einen Eintrag // setup:{section_id}")
    return re.match(r"\s*#include\s+", matches[0]) is not None


def set_section(text, section_id, enabled):
    pattern = re.compile(
        rf'^(?P<indent>\s*)(?P<comment>//\s*)?(?P<include>#include\s+"[^"]+")\s*//\s*setup:{section_id}\s*$'
    )
    found = 0
    lines = []
    for line in text.splitlines():
        match = pattern.match(line)
        if match is None:
            lines.append(line)
            continue
        found += 1
        include = f'{match.group("indent")}{match.group("include")} // setup:{section_id}'
        lines.append(include if enabled else f'{match.group("indent")}// {match.group("include")} // setup:{section_id}')
    if found != 1:
        raise SystemExit(f"main.typ braucht genau einen Eintrag // setup:{section_id}")
    return "\n".join(lines) + "\n"


def strip_markers(text):
    stripped = re.sub(r"[ \t]*//[ \t]*setup:[a-z]+[ \t]*$", "", text, flags=re.MULTILINE)
    if not stripped.endswith("\n"):
        stripped += "\n"
    return stripped


def _variant_path(line):
    text = line.strip()
    if text.startswith(("├", "└", "│")):
        text = text[1:].strip()
    if not text.startswith("/"):
        return None
    return text


def available_fonts():
    try:
        result = subprocess.run(
            ["typst", "fonts", "--variants", "--font-path", str(FONT_DIR)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        detail = getattr(error, "stderr", None) or str(error)
        raise SystemExit(f"Schriften konnten nicht gelesen werden: {detail.strip()}")
    names = []
    project = set()
    current = None
    font_root = FONT_DIR.resolve()
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        if line[:1].isspace():
            path = _variant_path(line)
            if current is None or path is None:
                continue
            try:
                Path(path).resolve().relative_to(font_root)
            except ValueError:
                continue
            project.add(current)
            continue
        current = line.strip()
        if current not in names:
            names.append(current)

    def sort_key(name):
        if name in project:
            return (0, name.casefold())
        try:
            return (1, PREFERRED_FONTS.index(name))
        except ValueError:
            return (2, name.casefold())

    return sorted(names, key=sort_key)


def font_label(name):
    hint = FONT_HINTS.get(name)
    if hint is None:
        return name
    return f"{name} ({hint})"


def pick_font(preferred, fonts):
    if preferred in fonts:
        return preferred
    return fonts[0]


def heading_default(text_font, saved, fonts):
    if text_font != saved.get("font_text") and text_font in fonts:
        return text_font
    saved_heading = saved.get("font_heading", DEFAULT_HEADING_FONT)
    if saved_heading in fonts:
        return saved_heading
    return pick_font(text_font, fonts)


def render_data(answers):
    confidential = "true" if answers["confidential"] else "false"
    text_font = answers.get("font_text") or DEFAULT_TEXT_FONT
    heading_font = answers.get("font_heading") or DEFAULT_HEADING_FONT
    return f"""#let _fonts = (
  text: {typst_string(text_font)},
  heading: {typst_string(heading_font)},
)

#let _cover = (
  title: {typst_string(answers["title"])},
  type: {typst_string(answers["document_type"])},
  course: {typst_string(answers["study_program"])},
  date: {typst_string(answers["submission_date"])},
  place: {typst_string(answers["place"])},
  confidential: {confidential},
  company: (
    name: {typst_string(answers["company_name"])},
    short: {typst_string(answers["company_short"])},
    long: {typst_string(answers["company_long"])},
  ),
  people: (
    author: (
      name: {typst_string(answers["first_name"])},
      lastname: {typst_string(answers["last_name"])},
      number: {typst_string(answers["student_number"])},
      course: {typst_string(answers["student_course"])},
    ),
    company: {typst_string(answers["supervisor"])},
  ),
  logo: {typst_string(answers["logo_path"])},
)
"""


def model_heading(model):
    label = model["label"]
    if model.get("focus"):
        label = f"{label} - Fokus: Firmeninterne Inhalte"
    link = f'#link({typst_string(model["url"])})' if model.get("url") else None
    name = f'#strong({typst_string(label)})'
    if link is None:
        return name
    return f'{name} ({link})'


def render_ai(models):
    if not models:
        body = """  *KI-Unterstützung* \\
  Bei der Erstellung dieser Arbeit wurden keine Sprachmodelle oder andere KI-Werkzeuge eingesetzt."""
    else:
        entries = []
        for model in models:
            entries.append(f"  + {model_heading(model)}")
            for task_id in model.get("tasks", []):
                title, description = TASKS_BY_ID[task_id]
                entries.append(f"    + *{title}:* {description}")
        joined = "\n".join(entries)
        body = f"""  *KI-Unterstützung* \\
  Im Rahmen der Erstellung dieser Arbeit wurden die folgenden Sprachmodelle als unterstützende Werkzeuge eingesetzt:

  #set enum(numbering: "1.1.", full: true)

{joined}"""
    return f"""#import "../50-configuration/05-primary.typ": _primary
#import "../50-configuration/10-utils.typ": generateTitle

#show: _primary

#set heading(numbering: none)
#generateTitle("Hilfsmittel")
#rect(
  width: 100%,
  inset: 15pt,
  fill: rgb("#f9f9f9"),
  stroke: luma(200),
  radius: 3pt
)[
{body}
]
"""


def logo_choices():
    files = [
        path for path in sorted(LOGO_DIR.iterdir())
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]
    return files


def adopt_logo(source):
    extension = source.suffix.lower()
    if extension not in IMAGE_EXTENSIONS:
        raise ValueError(extension)
    LOGO_DIR.mkdir(parents=True, exist_ok=True)
    try:
        source.resolve().relative_to(LOGO_DIR.resolve())
        target_name = source.name
    except ValueError:
        target_name = f"company{extension}"
        destination = LOGO_DIR / target_name
        if not destination.exists() or source.resolve() != destination.resolve():
            shutil.copyfile(source, destination)
    return f"../20-assets/01-cover/{target_name}"


def load_saved():
    saved = {
        "first_name": "You",
        "last_name": "are",
        "student_number": "1234567",
        "student_course": "STG-TINF00B0",
        "study_program": "Informatik/Informationstechnik",
        "document_type": "Projektarbeit (T2000)",
        "title": "Some Title",
        "submission_date": datetime.now().strftime("%d.%m.%Y"),
        "place": "Stuttgart",
        "company_name": "Example Company",
        "company_short": "Example",
        "company_long": "Example Company",
        "supervisor": "Someone",
        "confidential": True,
        "logo_path": "../20-assets/01-cover/company.svg",
        "font_text": DEFAULT_TEXT_FONT,
        "font_heading": DEFAULT_HEADING_FONT,
    }
    main_text = MAIN_FILE.read_text(encoding="utf-8")
    saved["include_figures"] = section_enabled(main_text, "figures")
    saved["include_tables"] = section_enabled(main_text, "tables")
    if ANSWERS_FILE.is_file():
        try:
            loaded = json.loads(ANSWERS_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            loaded = None
        if isinstance(loaded, dict):
            saved.update({key: value for key, value in loaded.items() if key in saved or key == "ai_models"})
    return saved


def apply_answers(answers, compile_pdf=True):
    fonts = available_fonts()
    if not fonts:
        raise SystemExit("typst findet keine Schriftarten.")
    text_font = answers.get("font_text") or DEFAULT_TEXT_FONT
    heading_font = answers.get("font_heading") or DEFAULT_HEADING_FONT
    if text_font not in fonts:
        raise SystemExit(f"Schrift nicht verfügbar: {text_font}")
    if heading_font not in fonts:
        raise SystemExit(f"Schrift nicht verfügbar: {heading_font}")
    answers["font_text"] = text_font
    answers["font_heading"] = heading_font
    DATA_FILE.write_text(render_data(answers), encoding="utf-8")
    AI_FILE.write_text(render_ai(answers.get("ai_models", [])), encoding="utf-8")
    main_text = MAIN_FILE.read_text(encoding="utf-8")
    main_text = set_section(main_text, "figures", answers["include_figures"])
    main_text = set_section(main_text, "tables", answers["include_tables"])
    MAIN_FILE.write_text(main_text, encoding="utf-8")
    stored = {key: value for key, value in answers.items() if key != "ai_models"}
    stored["ai_models"] = answers.get("ai_models", [])
    ANSWERS_FILE.write_text(json.dumps(stored, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not compile_pdf:
        return
    subprocess.run(["cargo", "make"], cwd=ROOT, check=True)
    MAIN_FILE.write_text(strip_markers(MAIN_FILE.read_text(encoding="utf-8")), encoding="utf-8")
    README_FILE.write_text(f'# {answers["title"]}\n', encoding="utf-8")


def require(value, cancelled="Eingabe abgebrochen."):
    if value is None:
        raise SystemExit(cancelled)
    return value


def ask_text(questionary, style, label, default):
    return require(questionary.text(
        label,
        default=default,
        style=style,
        validate=lambda value: True if value.strip() else "Bitte einen Wert eingeben.",
    ).ask()).strip()


def ask_tasks(questionary, style, previous):
    if previous is not None:
        reuse = require(questionary.confirm(
            "Dieselben Aufgaben wie beim vorherigen Modell?",
            default=True,
            style=style,
        ).ask())
        if reuse:
            return list(previous)
    choices = [
        questionary.Choice(f"{title}: {body}", value=task_id)
        for task_id, title, body in TASKS
    ]
    selected = require(questionary.checkbox(
        "Was wurde damit gemacht?",
        choices=choices,
        style=style,
        instruction="Leertaste auswählen, Enter bestätigen",
    ).ask())
    return list(selected)


def ask_models(questionary, style):
    choices = [questionary.Choice(model["label"], value=model["id"]) for model in MODELS]
    choices.append(questionary.Choice("Anderes Modell", value="custom"))
    while True:
        selected = require(questionary.checkbox(
            "Welche Modelle?",
            choices=choices,
            style=style,
            instruction="Leertaste auswählen, Enter bestätigen",
        ).ask())
        if selected:
            return selected
        style_console_note("Mindestens ein Modell auswählen oder die KI-Frage mit Nein beantworten.")


def style_console_note(message):
    from rich.console import Console
    Console().print(f"[yellow]{message}[/yellow]")


def ask_logo(questionary, style, current):
    files = logo_choices()
    current_name = Path(current).name
    choices = []
    for path in files:
        label = path.name
        if path.name == "dhbw.svg":
            label = "dhbw.svg (Logo der DHBW)"
        choices.append(questionary.Choice(label, value=path.name))
    choices.append(questionary.Choice("Andere Datei angeben", value="__other__"))
    settings = {"style": style}
    if any(path.name == current_name for path in files):
        settings["default"] = current_name
    while True:
        selected = require(questionary.select("Firmenlogo", choices=choices, **settings).ask())
        if selected != "__other__":
            return adopt_logo(LOGO_DIR / selected)
        raw_path = require(questionary.path("Pfad zum Logo", style=style).ask()).strip()
        source = Path(raw_path).expanduser()
        if not source.is_file():
            style_console_note(f"Datei nicht gefunden: {raw_path}")
            continue
        if source.suffix.lower() not in IMAGE_EXTENSIONS:
            style_console_note("Erlaubt sind svg, png, jpg und jpeg.")
            continue
        return adopt_logo(source)


def run_tui():
    try:
        import questionary
        from rich.console import Console
        from rich.panel import Panel
    except ImportError:
        raise SystemExit("Die Oberfläche fehlt. Bitte ./setup.sh starten.")
    console = Console()
    style = questionary.Style([
        ("qmark", "fg:cyan bold"),
        ("question", "bold"),
        ("answer", "fg:cyan"),
        ("pointer", "fg:cyan bold"),
        ("highlighted", "fg:cyan bold"),
        ("selected", "fg:green"),
        ("instruction", "fg:#8a8a8a"),
    ])
    saved = load_saved()
    console.print(Panel.fit(
        "[bold]Angaben für Deckblatt, Schrift, Verzeichnisse und Hilfsmittel[/bold]\nEnter übernimmt den vorgeschlagenen Wert.",
        title="[cyan]DHBW Praxisarbeit[/cyan]",
        border_style="cyan",
    ))
    console.rule("[cyan]Person und Arbeit")
    answers = {
        "first_name": ask_text(questionary, style, "Vorname", saved["first_name"]),
        "last_name": ask_text(questionary, style, "Nachname", saved["last_name"]),
        "student_number": ask_text(questionary, style, "Matrikelnummer", saved["student_number"]),
        "student_course": ask_text(questionary, style, "Kurs", saved["student_course"]),
        "study_program": ask_text(questionary, style, "Studiengang", saved["study_program"]),
        "document_type": require(questionary.select(
            "Art der Arbeit",
            choices=list(DOCUMENT_TYPES),
            default=saved["document_type"],
            style=style,
        ).ask()),
        "title": ask_text(questionary, style, "Titel", saved["title"]),
        "submission_date": require(questionary.text(
            "Abgabedatum",
            default=saved["submission_date"],
            style=style,
            validate=lambda value: True if valid_date(value.strip()) else "Datum als TT.MM.JJJJ eingeben.",
        ).ask()).strip(),
        "place": ask_text(questionary, style, "Ort", saved["place"]),
    }
    console.rule("[cyan]Unternehmen")
    answers.update({
        "company_name": ask_text(questionary, style, "Unternehmen", saved["company_name"]),
        "company_short": ask_text(questionary, style, "Kurzform", saved["company_short"]),
        "company_long": ask_text(questionary, style, "Langform", saved["company_long"]),
        "supervisor": ask_text(questionary, style, "Betreuer im Unternehmen", saved["supervisor"]),
        "confidential": require(questionary.confirm(
            "Sperrvermerk aufnehmen?",
            default=bool(saved["confidential"]),
            style=style,
        ).ask()),
        "logo_path": ask_logo(questionary, style, saved["logo_path"]),
    })
    console.rule("[cyan]Schrift")
    fonts = available_fonts()
    if not fonts:
        raise SystemExit("typst findet keine Schriftarten.")
    console.print(Panel.fit(
        "Die Debian-Pakete dieser Vorlage darfst du mit der Arbeit nutzen.\n"
        "Für jede andere Schrift auf diesem Rechner oder in 20-assets/00-fonts brauchst du selbst die Lizenz, auch für die Weitergabe.\n"
        "Eigene Schriftdateien vor dem Setup in diesen Ordner kopieren. Sie stehen dann oben in der Liste.",
        title="[yellow]Lizenzen[/yellow]",
        border_style="yellow",
    ))
    if "Liberation Sans" in fonts:
        console.print(
            "[dim]Liberation Sans steht für Arial, Liberation Serif für Times New Roman, "
            "Carlito für Calibri und Caladea für Cambria. Code bleibt JetBrains Mono.[/dim]"
        )
    else:
        console.print("[dim]Code bleibt JetBrains Mono.[/dim]")
    font_choices = [questionary.Choice(font_label(name), value=name) for name in fonts]
    answers["font_text"] = require(questionary.select(
        "Schrift für den Text",
        choices=font_choices,
        default=pick_font(saved["font_text"], fonts),
        style=style,
        instruction="Code bleibt JetBrains Mono",
    ).ask())
    answers["font_heading"] = require(questionary.select(
        "Schrift für Überschriften",
        choices=font_choices,
        default=heading_default(answers["font_text"], saved, fonts),
        style=style,
        instruction="Code bleibt JetBrains Mono",
    ).ask())
    console.rule("[cyan]Verzeichnisse")
    answers["include_figures"] = require(questionary.confirm(
        "Abbildungsverzeichnis?",
        default=bool(saved["include_figures"]),
        style=style,
    ).ask())
    answers["include_tables"] = require(questionary.confirm(
        "Tabellenverzeichnis?",
        default=bool(saved["include_tables"]),
        style=style,
    ).ask())
    console.rule("[cyan]Hilfsmittel")
    used = require(questionary.confirm("Sprachmodelle eingesetzt?", default=True, style=style).ask())
    models = []
    if used:
        selected_ids = ask_models(questionary, style)
        if "custom" in selected_ids:
            while require(questionary.confirm("Noch ein eigenes Modell?", default=False, style=style).ask()):
                selected_ids.append("custom")
        custom_count = 0
        previous_tasks = None
        for model_id in selected_ids:
            if model_id == "custom":
                custom_count += 1
                label = ask_text(questionary, style, "Name des Modells", "")
                url = require(questionary.text("Adresse, leer lassen falls keine", default="", style=style).ask()).strip()
                model = {"id": f"custom-{custom_count}", "label": label, "url": url}
            else:
                model = dict(next(item for item in MODELS if item["id"] == model_id))
            console.print(f"\n[bold cyan]{model['label']}[/bold cyan]")
            model["tasks"] = ask_tasks(questionary, style, previous_tasks)
            previous_tasks = model["tasks"]
            model["focus"] = require(questionary.confirm(
                "Fokus: Firmeninterne Inhalte?",
                default=bool(model.get("internal_default")),
                style=style,
            ).ask())
            models.append({
                "label": model["label"],
                "url": model.get("url", ""),
                "focus": model["focus"],
                "tasks": model["tasks"],
            })
    answers["ai_models"] = models
    console.rule("[cyan]Schreiben")
    apply_answers(answers)
    console.print("[green]PDF geschrieben nach build/main.pdf.[/green]")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--apply":
        apply_answers(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
        return
    run_tui()


if __name__ == "__main__":
    main()
