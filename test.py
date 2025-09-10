#!/usr/bin/env python3
"""Simple CLI TODO manager

Usage:
  - Add a task:    python todo.py add "Buy milk"
  - List tasks:    python todo.py list
  - Complete task: python todo.py done 2
  - Remove task:   python todo.py remove 3

The tasks are stored in a JSON file in the user's home directory (~/.todo.json).
This is intentionally dependency-free so you can commit and run immediately.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Optional

TASK_FILE = os.path.join(os.path.expanduser('~'), '.todo.json')


@dataclass
class Task:
    id: int
    title: str
    created_at: str
    done: bool = False
    done_at: Optional[str] = None

    @staticmethod
    def from_dict(d: dict) -> "Task":
        return Task(
            id=d['id'],
            title=d['title'],
            created_at=d['created_at'],
            done=d.get('done', False),
            done_at=d.get('done_at'),
        )


def load_tasks() -> List[Task]:
    if not os.path.exists(TASK_FILE):
        return []
    try:
        with open(TASK_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return [Task.from_dict(d) for d in data]
    except Exception as e:
        print(f'Erro ao ler o ficheiro de tasks: {e}', file=sys.stderr)
        return []


def save_tasks(tasks: List[Task]) -> None:
    try:
        with open(TASK_FILE, 'w', encoding='utf-8') as f:
            json.dump([asdict(t) for t in tasks], f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f'Erro ao gravar o ficheiro de tasks: {e}', file=sys.stderr)


def next_id(tasks: List[Task]) -> int:
    if not tasks:
        return 1
    return max(t.id for t in tasks) + 1


def cmd_add(title: str) -> None:
    tasks = load_tasks()
    tid = next_id(tasks)
    now = datetime.utcnow().isoformat() + 'Z'
    task = Task(id=tid, title=title, created_at=now)
    tasks.append(task)
    save_tasks(tasks)
    print(f'Task adicionada: [{task.id}] {task.title}')


def cmd_list(show_all: bool = False) -> None:
    tasks = load_tasks()
    if not tasks:
        print('Nenhuma task encontrada.')
        return
    for t in tasks:
        if not show_all and t.done:
            continue
        status = '✓' if t.done else ' '
        print(f'[{t.id}] [{status}] {t.title} (criada: {t.created_at})')


def find_task(tasks: List[Task], tid: int) -> Optional[Task]:
    for t in tasks:
        if t.id == tid:
            return t
    return None


def cmd_done(tid: int) -> None:
    tasks = load_tasks()
    t = find_task(tasks, tid)
    if not t:
        print(f'Task com id {tid} não encontrada.', file=sys.stderr)
        return
    if t.done:
        print(f'Task [{tid}] já está marcada como feita.')
        return
    t.done = True
    t.done_at = datetime.utcnow().isoformat() + 'Z'
    save_tasks(tasks)
    print(f'Task marcada como feita: [{t.id}] {t.title}')


def cmd_remove(tid: int) -> None:
    tasks = load_tasks()
    t = find_task(tasks, tid)
    if not t:
        print(f'Task com id {tid} não encontrada.', file=sys.stderr)
        return
    tasks = [x for x in tasks if x.id != tid]
    save_tasks(tasks)
    print(f'Task removida: [{t.id}] {t.title}')


def cmd_clear_done() -> None:
    tasks = load_tasks()
    before = len(tasks)
    tasks = [t for t in tasks if not t.done]
    save_tasks(tasks)
    removed = before - len(tasks)
    print(f'Removidas {removed} tasks concluídas.')


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Simple TODO manager')
    sub = parser.add_subparsers(dest='cmd', required=True)

    a_add = sub.add_parser('add', help='Adiciona uma nova task')
    a_add.add_argument('title', type=str, help='Título da task', nargs='+')

    sub.add_parser('list', help='Lista tasks pendentes')
    a_list_all = sub.add_parser('list_all', help='Lista todas as tasks, inclusive as feitas')

    a_done = sub.add_parser('done', help='Marca uma task como feita')
    a_done.add_argument('id', type=int, help='ID da task')

    a_remove = sub.add_parser('remove', help='Remove uma task')
    a_remove.add_argument('id', type=int, help='ID da task')

    sub.add_parser('clear_done', help='Remove todas as tasks feitas')

    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    args = parse_args(argv)

    if args.cmd == 'add':
        title = ' '.join(args.title)
        cmd_add(title)
    elif args.cmd == 'list':
        cmd_list(show_all=False)
    elif args.cmd == 'list_all':
        cmd_list(show_all=True)
    elif args.cmd == 'done':
        cmd_done(args.id)
    elif args.cmd == 'remove':
        cmd_remove(args.id)
    elif args.cmd == 'clear_done':
        cmd_clear_done()
    else:
        print('Comando desconhecido', file=sys.stderr)
        return 2

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
