import asyncio
import re
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

import httpx

HABR = "Хабр Карьера"
YANDEX = "Яндекс"


def parse_habr(content):
    for item in ET.fromstring(content).findall("./channel/item"):
        link = item.findtext("link", "")
        if not re.fullmatch(r"https://career\.habr\.com/vacancies/\d+", link):
            continue
        desc = item.findtext("description", "")
        title = item.findtext("title", "")
        name = re.search(r"Требуется «(.+)»", title)
        place = desc.split("». ", 1)[-1].split(". ", 1)[0]
        countries = re.findall(r"\(([А-ЯЁ][А-Яа-яё -]{1,40})\)", place)
        yield dict(title=(name[1] if name else title).strip(),
                   company=item.findtext("author") or HABR, url=link,
                   location=place if countries else ("Удалённо" if "удалённо" in desc else ""),
                   countries=sorted(set(countries)), source=HABR,
                   text=desc.split("Требуемые навыки:")[-1])


async def habr(client):
    async def page(index):
        response = await client.get("https://career.habr.com/vacancies/rss", params={"page": index})
        return list(parse_habr(response.raise_for_status().content))

    items = []
    for index in range(1, 14, 2):
        pair = await asyncio.gather(page(index), page(index + 1), return_exceptions=True)
        for rows in pair:
            if isinstance(rows, list):
                items.extend(rows)
        if not any(isinstance(rows, list) and rows for rows in pair):
            break
    return items


async def yandex(client):
    items = []
    path = "/jobs/api/jobs/publications?page_size=40"
    for _ in range(10):
        if not path or not path.startswith("/jobs/api/jobs/publications?"):
            break
        try:
            res = await client.get(urljoin("https://yandex.ru", path))
            data = res.raise_for_status().json()
        except (httpx.HTTPError, ValueError):
            break
        for row in data["results"]:
            vacancy = row.get("vacancy") or {}
            slug = row.get("publication_slug_url")
            if not slug or row.get("status") != "published":
                continue
            items.append(dict(title=row["title"], company=YANDEX,
                              url="https://yandex.ru/jobs/vacancies/" + slug,
                              source=YANDEX, location=", ".join(c["name"] for c in vacancy.get("cities", [])),
                              text=(row.get("short_summary") or "") + " " +
                              " ".join(s["name"] for s in vacancy.get("skills", []))))
        path = data.get("next")
    return items


async def load(name):
    async with httpx.AsyncClient(timeout=7, follow_redirects=True) as client:
        return await (habr(client) if name == HABR else yandex(client))

