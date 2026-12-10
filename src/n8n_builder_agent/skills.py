"""Read-only access to the skill library (SKILL.md folders) and specification templates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    path: Path


class SkillLibrary:
    """Loads skills in the Agent Skills layout: <dir>/<name>/SKILL.md with YAML frontmatter."""

    def __init__(self, skills_dir: Path, templates_dir: Path):
        self.skills_dir = Path(skills_dir)
        self.templates_dir = Path(templates_dir)
        self.skills: dict[str, Skill] = {}
        for skill_md in sorted(self.skills_dir.glob("*/SKILL.md")):
            meta = _frontmatter(skill_md.read_text(encoding="utf-8"))
            name = meta.get("name") or skill_md.parent.name
            self.skills[name] = Skill(name, str(meta.get("description", "")).strip(), skill_md.parent)

    def catalog(self) -> str:
        return "\n".join(f"- {s.name}: {s.description}" for s in self.skills.values())

    def files(self, name: str) -> list[str]:
        skill = self._get(name)
        return sorted(
            p.relative_to(skill.path).as_posix()
            for p in skill.path.rglob("*")
            if p.is_file() and p.suffix in {".md", ".json", ".ts", ".txt"}
        )

    def read(self, name: str, file: str = "SKILL.md") -> str:
        skill = self._get(name)
        target = (skill.path / file).resolve()
        if skill.path.resolve() not in target.parents or not target.is_file():
            raise FileNotFoundError(f"{file} is not a file of skill {name}. Files: {self.files(name)}")
        return target.read_text(encoding="utf-8")

    def template_names(self) -> list[str]:
        return sorted(p.stem for p in self.templates_dir.glob("*.md"))

    def template(self, name: str) -> str:
        if name not in self.template_names():
            raise FileNotFoundError(f"Unknown template {name}. Templates: {self.template_names()}")
        return (self.templates_dir / f"{name}.md").read_text(encoding="utf-8")

    def _get(self, name: str) -> Skill:
        if name not in self.skills:
            raise KeyError(f"Unknown skill {name}. Skills: {sorted(self.skills)}")
        return self.skills[name]


def _frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    data = yaml.safe_load(text[3:end]) or {}
    return data if isinstance(data, dict) else {}
