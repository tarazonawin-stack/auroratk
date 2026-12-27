import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (HERE / "KERNEL.md").is_file()
ROOT = HERE if SOURCE else HERE.parent
CORE = ROOT if SOURCE else ROOT / "docs/kernel"
ROLES = ROOT / ("plantillas/roles" if SOURCE else "docs/roles")
SKILLS = ROOT / ("plantillas/skills" if SOURCE else ".agents/skills")
TASKS = {
    "analizar": ("analista", "R01", None),
    "planificar": ("coordinador", "R02", None),
    "implementar": ("especialista", "R03", None),
    "revisar": ("revisor", "R12", None),
    "avance": ("avance", None, None),
    "interfaz": (None, "R15", None),
    "cerrar": (None, None, "cerrar-sesion"),
    "pr-riesgo-2-3": (None, None, "con-tus-palabras"),
}


INTENTS = {
    "interfaz": r"interfaz|diseño visual|web design|ui",
    "analizar": r"analiza[r]?|analyze|analyse",
    "planificar": r"planifica[r]?|plan|prepara un plan",
    "implementar": r"implementa[r]?|implement|corrige|arregla|fix",
    "revisar": r"revisa[r]?|review|audita[r]?|audit",
    "avance": r"avance|progreso|progress|status|estado del proyecto",
    "cerrar": r"cerrar? sesi[oó]n|cierra (?:la )?sesi[oó]n|end session|close session",
    "pr-riesgo-2-3": r"pr (?:de )?(?:riesgo|risk) [23]|risk [23] pr",
}


def handoffs(task, visual=False):
    """Build a sequence for the host. A review always requires a new session."""
    routes = {
        "analizar": ["analizar", "planificar"],
        "planificar": ["planificar", "implementar", "revisar", "cerrar"],
        "implementar": ["implementar", "revisar", "cerrar"],
        "interfaz": ["interfaz", "revisar", "cerrar"],
        "revisar": ["revisar", "cerrar"],
    }
    steps = routes.get(task, [task]).copy()
    if visual and "interfaz" not in steps:
        steps.insert(0, "interfaz")
    return [{"task": key, "role": TASKS[key][0], "skill": TASKS[key][2],
             "independent": key == "revisar", "after": steps[i - 1] if i else None}
            for i, key in enumerate(steps)]


def infer_task(request):
    text = " ".join(request.casefold().split())
    if re.search(r"\b(?:no|sin|nunca|never|not|avoid|don't)\b", text):
        return None
    hits = [key for key, pattern in INTENTS.items() if re.search(rf"\b(?:{pattern})\b", text)]
    if len(hits) == 2 and "interfaz" in hits:
        hits.remove("interfaz")
    return hits[0] if len(hits) == 1 else None


def settings(parser, profiles):
    path = ROOT / "aurora.toml"
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except (OSError, ValueError) as error:
        parser.error(str(error))
    cfg = data.get("context", {})
    if not isinstance(cfg, dict) or set(cfg) - {"budget", "lessons", "profiles"}:
        parser.error("Invalid [context] in aurora.toml")
    for key in ("budget", "lessons"):
        if key in cfg and (type(cfg[key]) is not int or cfg[key] < 1):
            parser.error(f"Invalid context.{key}")
    names = cfg.get("profiles", [])
    if not isinstance(names, list) or any(not isinstance(n, str) or n not in profiles for n in names):
        parser.error("Invalid context.profiles")
    return cfg


def lessons(tags, limit):
    """Select at most three recent, distinct evidence notes from this checkout."""
    path = ROOT / "docs/LECCIONES.md"
    if not path.is_file():
        return []
    matches = []
    for line in reversed(path.read_text(encoding="utf-8").splitlines()):
        note = re.fullmatch(r"- \[([\w, -]+)\] (.{1,400})", line)
        if not note or not tags.intersection(note[1].replace(",", " ").split()):
            continue
        if note[2] not in matches:
            matches.append(note[2])
        if len(matches) == limit:
            break
    return matches


def context(args):
    """Select complete sections without changing the project or agent settings."""
    profiles = {p.stem: p for p in (CORE / "perfiles").glob("*.md") if p.stem != "README"}
    kernel = (CORE / "KERNEL.md").read_text(encoding="utf-8")
    rules = {part[2:5]: part.strip() for part in re.split(r"(?m)(?=^\*\*R\d\d |^##)", kernel)
             if part.startswith("**R")}
    parser = argparse.ArgumentParser(prog="aurora.py context" if SOURCE else "scripts/aurora_context.py")
    skills = {p.parent.name: p for p in SKILLS.glob("*/SKILL.md")}
    parser.add_argument("--skill", choices=sorted(skills), action="append", default=[])
    parser.add_argument("--lessons", action="store_true")
    parser.add_argument("rules", nargs="*", type=str.upper)
    parser.add_argument("--profile", choices=sorted(profiles), action="append", default=[])
    parser.add_argument("--resume", action="store_true")
    cfg = settings(parser, profiles)
    parser.add_argument("--budget", type=int, default=cfg.get("budget", 8000), help="Maximum document characters")
    parser.add_argument("--tokens", action="store_true", help="Count o200k_base tokens with optional tiktoken")
    parser.add_argument("--task", choices=TASKS, action="append", default=[],
                        help="Repite para compartir contexto / Repeat to share context")
    parser.add_argument("--team", action="store_true", help="Output a JSON handoff plan for the agent host")
    parser.add_argument("--request", help="Suggest one task from a short Spanish or English request")
    opts = parser.parse_args(args)
    if opts.request is not None and not opts.task:
        inferred = infer_task(opts.request)
        if not inferred:
            parser.error("Sin tarea inequívoca. Usa --task: " + ", ".join(TASKS))
        opts.task.append(inferred)
        print(f"Tarea sugerida: {inferred}", file=sys.stderr)
    tasks = list(dict.fromkeys(opts.task))
    parts = []
    if opts.task and not opts.profile:
        opts.profile = cfg.get("profiles", []).copy()
    visual = "interfaz" in tasks or (opts.request and re.search(
        rf"\b(?:{INTENTS['interfaz']})\b", opts.request, re.I))
    if opts.team:
        if not opts.task:
            parser.error("--team requires --task or --request")
        if len(tasks) != 1:
            parser.error("--team requires a single task")
        print(json.dumps(handoffs(tasks[0], bool(visual))))
        return 0
    if visual:
        opts.profile.append("tipo-web")
        parts.append("Web: registra pantalla, viewport, teclado, estados y evidencia de rendimiento. "
                     "Distingue mediciones de laboratorio de datos reales.")
    for task in tasks:
        role, rule, skill = TASKS[task]
        if role:
            path = ROLES / f"{role}.md"
            if not path.is_file():
                parser.error(f"Missing role: {role}")
            parts.append(path.read_text(encoding="utf-8").strip())
        if rule:
            opts.rules.append(rule)
        if skill:
            if skill not in skills:
                parser.error(f"Missing skill: {skill}")
            opts.skill.append(skill)
        opts.lessons = True
    if opts.resume:
        state = ROOT / "docs/ESTADO.md"
        if not state.is_file():
            parser.error("Missing docs/ESTADO.md")
        parts.append(state.read_text(encoding="utf-8").strip())
    for key in dict.fromkeys(opts.rules):
        if key not in rules:
            parser.error(f"Unknown rule: {key}")
        parts.append(rules[key])
    for key in dict.fromkeys(opts.skill):
        parts.append(skills[key].read_text(encoding="utf-8").strip())
    if opts.lessons or opts.resume:
        tags = set(opts.rules + opts.profile + opts.skill) or {"general"}
        notes = lessons(tags, cfg.get("lessons", 3))
        if notes or opts.lessons:
            parts.append("Antecedentes para verificar:\n" + "\n".join(notes or ["Sin coincidencias."]))
    for key in dict.fromkeys(opts.profile):
        if key not in profiles:
            parser.error(f"Missing profile: {key}")
        section = profiles[key].read_text(encoding="utf-8").strip()
        if opts.task and len("\n\n".join([*parts, section])) > opts.budget:
            parts.append(f"Perfil pendiente: --profile {key}")
        else:
            parts.append(section)
    if not parts:
        parts = [part.splitlines()[0] for part in rules.values()]
        parts.append("Tasks: " + ", ".join(TASKS))
        parts.append("Profiles: " + ", ".join(sorted(profiles)))
        for name, path in sorted(skills.items()):
            description = re.search(r"^description: (.+)$", path.read_text(encoding="utf-8"), re.M)
            parts.append(f"--skill {name}: {description[1] if description else name}")
    result = "\n\n".join(parts)
    if len(result) > opts.budget:
        parser.error(f"{len(result)} characters exceed budget {opts.budget}. Select fewer sections.")
    if opts.tokens:
        try:
            import tiktoken
            count = len(tiktoken.get_encoding("o200k_base").encode_ordinary(result))
        except (ImportError, OSError, ValueError) as error:
            parser.error(f"tiktoken: {error}")
        print(f"{count} tokens (o200k_base)", file=sys.stderr)
    sys.stdout.reconfigure(encoding="utf-8")
    print(result)
    print(f"{len(result)}/{opts.budget} characters", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(context(sys.argv[1:]))
