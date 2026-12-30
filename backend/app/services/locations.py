import re

# Exact city or country tokens only. Neither the employer nor the language
# of an advert establishes the job's location.
locations = {
    "Россия": "Russia|Russian Federation|Moscow|Москва|Санкт-Петербург|Казань|Новосибирск|Нижний Новгород|Сочи|Воронеж|Екатеринбург|Томск|Самара|Пермь|Ростов-на-Дону|Краснодар|Уфа|Тюмень|Челябинск|Иннополис|Омск|Саратов|Владивосток|Красноярск|Калининград|Ижевск|Ярославль|Иркутск|Рязань|Белгород|Тула|Сириус|Долгопрудный|Зеленоград",
    "США": "Detroit|Columbus|USA|United States|United States of America|US|Austin|Boston|Charlotte|Dallas|Miami|New York City|New York|San Francisco|Washington DC|Washington|Chicago|Seattle|California|Los Angeles|San Diego|New Jersey|Denver|Phoenix|Palo Alto|Tysons|Texas",
    "Канада": "Canada|Alberta|British Columbia|Manitoba|Quebec|Toronto|Ontario|Vancouver|Montreal",
    "Германия": "Germany|Deutschland|Berlin|Munich|München|Hamburg|Frankfurt|Stuttgart|Rosenheim|Wedel|Köln|Düsseldorf|Cologne|Leipzig|Karlsruhe|Bonn|Dresden|Hannover|Nürnberg",
    "Великобритания": "United Kingdom|UK|Great Britain|London|England|Scotland",
    "Индия": "India|Bangalore|Bengaluru|Gurugram|Mumbai|Hyderabad|New Delhi",
    "Испания": "Spain|Barcelona|Madrid", "Австралия": "Australia|Sydney|Melbourne",
    "Франция": "France|Paris", "Ирландия": "Ireland|Dublin|Cork",
    "Бразилия": "Brazil|São Paulo", "Мексика": "Mexico|Mexico City",
    "Китай": "China|Beijing|Шанхай|Shanghai|Hong Kong", "Сингапур": "Singapore",
    "Италия": "Italy|Milan", "Румыния": "Romania", "Швейцария": "Switzerland|Zurich",
    "Южная Корея": "South Korea|Seoul", "Польша": "Poland|Warsaw",
    "Израиль": "Israel|Tel Aviv", "Швеция": "Sweden|Stockholm",
    "Нидерланды": "Netherlands|The Netherlands|Amsterdam", "Япония": "Tokyo|Japan",
    "ЮАР": "South Africa", "Норвегия": "Norway", "Португалия": "Portugal",
    "Греция": "Greece", "Малайзия": "Malaysia", "Коста-Рика": "Costa Rica",
    "Казахстан": "Kazakhstan|Алматы|Астана", "Сербия": "Serbia|Белград",
    "Беларусь": "Belarus|Минск", "Армения": "Armenia|Ереван",
    "Узбекистан": "Uzbekistan|Ташкент", "Грузия": "Georgia|Тбилиси",
    "Венгрия": "Hungary",
    "Кипр": "Cyprus|Лимассол", "Турция": "Turkey|Стамбул", "ОАЭ": "UAE|Dubai|Дубай",
}
lookup = {token.casefold(): country for country, names in locations.items()
          for token in [country, *names.split("|")]}


def countries(location):
    parts = re.split(r"[,;|/()]", location or "")
    return sorted({lookup[p.strip().casefold()] for p in parts if p.strip().casefold() in lookup})
