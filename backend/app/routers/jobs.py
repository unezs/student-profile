import asyncio
import html
import json
import re
import time

from urllib.parse import urlparse

import httpx
from starlette.concurrency import run_in_threadpool
from fastapi import APIRouter, Depends
from app.database import get_db, base_dir
from app.models import Skill
from app.services.locations import countries
from app.services import russian_jobs as ru

router = APIRouter(prefix="/api/v1/jobs")
boards = {"GitLab": "job-boards.greenhouse.io", "Elastic": "jobs.elastic.co", "MongoDB": "www.mongodb.com"}
sources = {
    **{k: (f"https://boards-api.greenhouse.io/v1/boards/{k.lower()}/jobs?content=true", "jobs", v)
       for k, v in boards.items()},
    "Remotive": ("https://remotive.com/api/remote-jobs", "jobs", "remotive.com"),
    "Arbeitnow": ("https://www.arbeitnow.com/api/job-board-api", "data", "arbeitnow.com"),
}
roles = {
    "frontend": r"фронт[еэ]нд|front.?end|react|vue|angular|javascript|web developer",
    "python-backend": r"python|django|fastapi|back.?end",
    "java-backend": r"\bjava\b|spring boot",
    "fullstack": r"full.?stack",
    "data-analyst": r"аналитик данных|продуктовый аналитик|data analyst|analytics|business intelligence|datenanalyst",
    "system-analyst": r"системн\w* аналитик|бизнес-аналитик|(business|systems?|it) analyst|requirements engineer",
    "data-scientist": r"data scien|applied scientist",
    "devops": r"devops|site reliability|sre|platform engineer|cloud engineer",
    "qa": r"\bqa\b|тестировщик|тестировани|test engineer|tester|quality assurance",
    "ml": r"машинн\w+ обучени|machine learning|mlops|\bml\b|\bai\b|deep learning",
}
aliases = {
    "JavaScript": r"javascript|js", "React": r"react(?:\.?js)?", "REST API": r"rest(?:ful)?(?: ?api)?",
    "PostgreSQL": r"postgres(?:ql)?", "Тестирование": r"тестирован\w*|testing|tests?|qa",
    "Статистика": r"statistics|статистика", "Машинное обучение": r"machine ?learning|ml|машинное ?обучение",
    "ООП": "ооп|oop|object.oriented", "Kubernetes": "kubernetes|k8s", "CI/CD": r"ci.?cd",
    "Алгоритмы": "algorithms?|алгоритмы", "Node.js": r"node\.?js", "Vue.js": r"vue(?:\.?js)?",
    "Визуализация данных": "data visualization", "CSS": "css3?", "HTML": "html5?",
}
feeds = [ru.HABR, ru.YANDEX, *sources]
lock = asyncio.Lock()
retry_at = {}
_cached = None
_expires = 0.0


async def feed(name):

    path = base_dir / ".local" / (name + ".json")
    now = time.time()
    cached = []
    if path.exists():
        try:
            cached = json.loads(path.read_text(encoding="utf-8"))
            if now - path.stat().st_mtime < 21600:
                return cached, False
        except (ValueError, OSError):
            pass
    if retry_at.get(name, 0) <= now:
        retry_at[name] = now + 120
        try:
            if name in (ru.HABR, ru.YANDEX):
                items = await asyncio.wait_for(ru.load(name), timeout=24)
                if not items:
                    return cached, True
            else:
                url, key, host = sources[name]
                async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
                    response = await client.get(url)
                    rows = response.raise_for_status().json()[key]
                items = []
                for row in rows:
                    link = row.get("url") or row.get("absolute_url", "")
                    parsed = urlparse(link)
                    if parsed.scheme != "https" or parsed.hostname not in (host, "www." + host):
                        continue
                    desc = re.sub("<[^>]*>", " ", html.unescape(row.get("description") or row.get("content") or ""))
                    if name in boards:
                        row["company_name"] = name
                        row["location"] = (row.get("location") or {}).get("name")
                    items.append(dict(title=row["title"], company=row["company_name"], url=link,
                                      location=row.get("location") or row.get("candidate_required_location"),
                                      source=name, text=desc[:18000]))
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
            return items, False
        except (httpx.HTTPError, OSError, ValueError, KeyError, TypeError, asyncio.TimeoutError):
            pass
    return cached, True


@router.get("")
async def jobs(db=Depends(get_db)):
    global _cached, _expires
    async with lock:
        if _cached is not None and time.monotonic() < _expires:
            return _cached
        results = await asyncio.gather(*(feed(name) for name in feeds))
        skills = [(s.id, s.name) for s in db.query(Skill)]
        _cached = await run_in_threadpool(match, results, skills)
        _expires = time.monotonic() + (30 if _cached["unavailable"] else 300)
        return _cached


def match(results, catalog):
    patterns = {sid: re.compile(r"(?<!\w)(?:" + aliases.get(name, re.escape(name)) + r")(?!\w)", re.I)
                for sid, name in catalog}
    items = []
    seen = set()
    links = set()
    for rows, _ in results:
        for row in rows:
            title = row["title"]
            codes = [code for code, pattern in roles.items() if re.search(pattern, title, re.I)]
            if not codes and not re.search("engineer|entwickler|разработ|инженер|аналитик|программист|developer|architect|software|data|analyst|programmer", title, re.I):
                continue
            text = title + " " + row["text"]
            skills = [i for i, pattern in patterns.items() if pattern.search(text)]
            location = row.get("location") or ""
            places = row.get("countries") or countries(location)
            key = (title, row["company"], location)
            if key in seen or row.get("url") in links:
                continue
            if skills:
                seen.add(key)
                if row.get("url"):
                    links.add(row["url"])
                items.append(dict({k: v for k, v in row.items() if k not in ("text","countries")}, countries=places, roles=codes, skills=skills))
    items.sort(key=lambda j: ("Россия" not in j["countries"], -len(j["skills"])))
    return dict(items=items, unavailable=[name for name, (_, failed) in zip(feeds, results) if failed])
