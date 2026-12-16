"""Срезы Stack Overflow Developer Survey 2026 для DevSecOps Roadmap."""

import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

SHA256 = "ad520b4d5d71f240141e63f0d6f81a3b1898cbdc69efe9ea985496533b15fc2c"
DEVOPS = "DevOps engineer or professional"
OTHER_ROLES = {
    "Site reliability engineer": "SRE",
    "Cloud infrastructure engineer": "Облачная инфраструктура",
    "Cybersecurity or InfoSec professional": "Информационная безопасность",
}
SECURITY = "Finding or fixing security, privacy, or compliance issues"
NO_AI = "I don’t use AI tools"
NO_ORG = "My organization does not currently use AI tools or agents for work"
CODING = "AI coding assistants or coding agents"
AGENTS = "AI agents or automated workflows"
TASKS = {
    "Analyzing data, logs, metrics, or query results": "Данные, логи, метрики, результаты запросов",
    "Debugging, troubleshooting, or refactoring code": "Отладка, диагностика, рефакторинг кода",
    "Finding or fixing security issues": "Поиск и исправление проблем безопасности",
    "Deploying, operating, or troubleshooting production systems": "Развёртывание, эксплуатация, диагностика production",
}
OPTIONS = ("CurrentlyUse", "ExpectMore", "ExpectLess", "DoNotPlanToUse", "NotInWorkflow")


def choices(value):
    return set(value.split(";")) - {"NA", ""}


def tabulate(rows):
    groups = {name: Counter() for name in ("Все роли", "DevOps", "↳ с задачами ИБ", *OTHER_ROLES.values())}
    tasks = {task: Counter() for task in TASKS}
    for row in rows:
        names = ["Все роли"]
        role = row["Role"]
        if role in OTHER_ROLES:
            names.append(OTHER_ROLES[role])
        if role == DEVOPS:
            names.append("DevOps")
            if SECURITY in choices(row["RoleFunctions"]):
                names.append("↳ с задачами ИБ")
            # Для одной задачи встречаются несколько отметок в одной анкете.
            answers = {key: choices(row["AIWork" + key]) for key in OPTIONS}
            for task, stats in tasks.items():
                selected = {key for key, values in answers.items() if task in values}
                if selected:
                    stats["responses"] += 1
                    stats.update(selected)
                    opposite = {"ExpectLess", "DoNotPlanToUse", "NotInWorkflow"}
                    if "ExpectMore" in selected and selected.isdisjoint(opposite):
                        stats["consistent_more"] += 1

        tools = choices(row["AISelect"])
        positive = bool(tools) and NO_AI not in tools
        daily = any(row[f"AIFreq_{n}"] == "Daily" for n in range(1, 5))
        for name in names:
            stats = groups[name]
            stats["total"] += 1
            stats["answers"] += bool(tools)
            stats["yes"] += positive
            stats["daily"] += positive and daily
            stats["mixed"] += NO_AI in tools and len(tools) > 1
            stats["coding"] += CODING in tools
            stats["agents"] += AGENTS in tools
            stats["both"] += CODING in tools and AGENTS in tools
            if row["AIUse"] == NO_ORG:
                stats["no_org"] += 1
                stats["personal_yes"] += positive
    return groups, tasks


def share(n, d):
    return f"{n} / {d} ({100*n/d:.1f}%)".replace(".", ",")


def report(groups, tasks):
    for name, g in groups.items():
        print(f"| {name} | {share(g['yes'], g['answers'])} | {share(g['yes'], g['total'])} "
              f"| {g['daily']} |")
    print()
    for name in ("DevOps", "↳ с задачами ИБ"):
        g = groups[name]
        print(f"| {name} | {share(g['coding'], g['answers'])} | {share(g['agents'], g['answers'])} "
              f"| {g['both']} | {g['mixed']} |")
    g = groups["Все роли"]
    print(f"\nAIUse = нет, AISelect = да → {g['personal_yes']} из {g['no_org']}\n")
    for task, t in tasks.items():
        print(f"| {TASKS[task]} | {share(t['ExpectMore'], t['responses'])} "
              f"| {t['consistent_more']} | {t['DoNotPlanToUse']} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="survey_results_public.csv за 2026 год")
    path = parser.parse_args().csv
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA256:
        parser.error("SHA-256 не совпадает. Проверьте версию CSV и загрузку через Git LFS.")
    with path.open(encoding="utf-8-sig", newline="") as source:
        report(*tabulate(csv.DictReader(source)))


if __name__ == "__main__":
    main()
