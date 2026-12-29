"""Общие части (взяты из авто-бота): тексты, картинки, Gemini, Telegram."""
import base64
import datetime as dt
import html
import json
import os
import re
import time
from io import BytesIO
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import requests
from PIL import Image

TIMEZONE = ZoneInfo(os.getenv("TIMEZONE", "Europe/Vilnius"))
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHANNEL = os.getenv("TELEGRAM_CHANNEL", "")  # закрытый канал: число вида -100…
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "")  # можно задать вручную; иначе бот выберет сам
GEMINI_API = "https://generativelanguage.googleapis.com/v1beta"
PREFERRED_MODELS = [m.strip() for m in os.getenv("PREFERRED_MODELS", "gemini-3.8-flash,gemini-3.6-flash,gemini-3-flash-preview").split(",") if m.strip()]
GEMINI_TIME_BUDGET = 6 * 60  # не дольше 6 минут на один запрос к ИИ
GEMINI_ROUNDS = 2            # кругов по моделям при перегрузке (было 4) — неудачные попытки тоже съедают дневной лимит
GEMINI_PAUSE = 13            # секунд между попытками: бесплатно 5 запросов в минуту на модель
ARTICLE_CHARS = 16000  # сколько текста статьи отдаём ИИ
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/140.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,ru;q=0.7",
}


def clean_text(raw, limit=300):
    text = re.sub(r"<[^>]+>", " ", raw or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def normalize_link(link):
    # обычные видео YouTube различаются только хвостом ?v=..., без него все ролики считались одной ссылкой (исправлено 29.12.2026)
    video = re.search(r"youtube\.com/watch\?(?:.*&)?v=([\w-]{11})", link, re.I)
    if video:
        return f"https://www.youtube.com/watch?v={video.group(1)}"
    return link.split("?")[0].rstrip("/").lower()


REPEAT_DAYS = 3650      # фотозоны не повторяем никогда
REPEAT_SIMILARITY = 0.6  # доля общих слов, при которой заголовки считаются одной историей


def title_words(title):
    """Значимые слова заголовка: без хвоста « - Источник», без коротких слов, в нижнем регистре."""
    t = str(title or "")
    parts = re.split(r"\s+[-–—|]\s+", t)
    if len(parts) > 1 and len(parts[-1]) <= 40:  # хвост с названием сайта (« - Cointelegraph»)
        t = " ".join(parts[:-1])
    return {w[:6] for w in re.findall(r"[^\W\d_]{4,}", t.lower())}


def same_story(a, b):
    wa, wb = title_words(a), title_words(b)
    if len(wa) < 3 or len(wb) < 3:
        return False
    common = len(wa & wb)
    return common >= 4 and common / min(len(wa), len(wb)) >= REPEAT_SIMILARITY


def recent_posted(state, days=REPEAT_DAYS):
    border = (dt.datetime.now(TIMEZONE) - dt.timedelta(days=days)).strftime("%Y-%m-%d")
    return [p for p in state["posted"] if p.get("date", "") >= border]


def already_posted(item_title, link, state):
    """True, если эта статья (по ссылке — за всё время) или эта же история (за REPEAT_DAYS дней) уже выходили."""
    key = normalize_link(link)
    if any(normalize_link(p["link"]) == key for p in state["posted"]):
        return True
    return any(same_story(item_title, p.get("source_title")) or same_story(item_title, p.get("headline"))
               for p in recent_posted(state))

IMG_ATTR_RE = re.compile(r'(?:src|data-src|data-lazy-src|data-original)=["\']([^"\']+)["\']', re.I)
SRCSET_RE = re.compile(r'(?:srcset|data-srcset)=["\']([^"\']+)["\']', re.I)
BAD_IMG_WORDS = re.compile(r"logo|icon|avatar|sprite|favicon|placeholder|blank|pixel|banner|badge|author|"
                           r"emoji|gravatar|doubleclick|/ads?/|advert|tracking|spacer|\.svg|\.gif|"
                           # с 15.12.2026: заглушки сайта (общая обложка для соцсетей) и вставки с чужих сайтов (фото автора)
                           r"meta-image|(?<!sites/)default|fallback|share-image|og-image-default|/embed/", re.I)


def _best_from_srcset(srcset):
    """Из srcset берём самый большой вариант картинки."""
    # с 22.12.2026: адреса могут содержать запятые (Car and Driver: ?crop=0.7xw:0.3xh;0,0.1xh) —
    # поэтому ищем пары «адрес ширинаw», а не делим по запятой
    pairs = re.findall(r"(\S+)\s+(\d+)w", srcset)
    if pairs:
        return max(pairs, key=lambda p: int(p[1]))[0].lstrip(",")
    first = srcset.strip().split()
    return first[0].rstrip(",") if first else ""


def photo_key(u):
    """Ключ «одно и то же фото»: без параметров, расширения и размеров в адресе
    (у Motor1 одно фото лежит как …/s1/….jpg, …/s3/….webp и т.д.)."""
    key = re.sub(r"\?.*$", "", u).lower()
    key = re.sub(r"\.(jpe?g|png|webp|avif)$", "", key)
    key = re.sub(r"/s\d/", "/s/", key)
    key = re.sub(r"[-_]\d{2,4}x\d{2,4}(?=[-_.]|$)", "", key)
    return key


def article_image_urls(page, url):
    """Все кандидаты в картинки статьи: og:image, JSON-LD, фото внутри текста статьи и её галереи."""
    found = []
    for prop in ("og:image", "twitter:image"):
        for pattern in (rf'<meta[^>]+(?:property|name)=["\']{prop}(?::url)?["\'][^>]+content=["\']([^"\']+)',
                        rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{prop}(?::url)?["\']'):
            found += re.findall(pattern, page, re.I)
    for block in re.findall(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page):
        found += re.findall(r'"(?:url|contentUrl)"\s*:\s*"(https?://[^"]+\.(?:jpe?g|png|webp)[^"]*)"', block, re.I)
    body = re.sub(r"(?is)<(script|style|noscript|nav|header|footer|aside|form)[^>]*>.*?</\1>", " ", page)
    article = re.search(r"(?is)<article[^>]*>(.*?)</article>", body)
    for tag in re.findall(r"(?is)<img\b[^>]*>|<source\b[^>]*>", article.group(1) if article else body):
        w = re.search(r'width=["\']?(\d+)', tag)
        if w and int(w.group(1)) < 400:
            continue
        srcset = SRCSET_RE.search(tag)
        if srcset:
            found.append(_best_from_srcset(srcset.group(1)))
        else:
            found += IMG_ATTR_RE.findall(tag)[:1]
    out, seen = [], set()
    for u in found:
        u = urljoin(url, html.unescape(u.strip()))
        key = photo_key(u)
        if not u.startswith("http") or BAD_IMG_WORDS.search(u) or u.startswith("data:") or key in seen:
            continue
        seen.add(key)
        out.append(u)
    return out


PHOTO_MEMORY = 1200


def _tiny_hash(img):
    """Отпечаток картинки 8×8 — чтобы не взять одно и то же фото в двух размерах."""
    small = img.convert("L").resize((8, 8))
    px = list(small.getdata())
    avg = sum(px) / len(px)
    return sum(1 << i for i, v in enumerate(px) if v > avg)


def _same_photo(fp, hashes):
    return any(bin(fp ^ int(other)).count("1") <= 6 for other in hashes)


def list_gemini_models():
    """Спрашивает у Google, какие модели доступны прямо сейчас, и сортирует их: лучшие — первыми."""
    if GEMINI_MODEL:
        return [GEMINI_MODEL]
    names = []
    try:
        r = requests.get(f"{GEMINI_API}/models", params={"key": GEMINI_KEY, "pageSize": 200}, timeout=30)
        r.raise_for_status()
        for m in r.json().get("models", []):
            name = m.get("name", "").replace("models/", "")
            if "generateContent" not in m.get("supportedGenerationMethods", []):
                continue
            if "flash" not in name or any(bad in name for bad in (
                    "image", "tts", "audio", "live", "embed", "thinking", "learnlm", "robotics", "computer")):
                continue
            names.append(name)
    except Exception as e:
        print(f"[!] Не удалось получить список моделей Gemini: {e}")

    def rank(name):
        version = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
        v = float(version.group(1)) if version else (50.0 if "latest" in name else 0.0)
        unstable = any(w in name for w in ("preview", "exp"))
        return (unstable, "lite" in name, re.search(r"-\d{3}$", name) is not None, -v)

    names = sorted(set(names), key=rank)
    # С 14.12.2026: берём только модели с бесплатным лимитом (у 3.7/3.5 его нет, flash-latest = та же 3.8)
    print(f"[..] Flash-модели у Google: {', '.join(names)}")
    usable = [m for m in PREFERRED_MODELS if m in names]
    if usable:
        print(f"[ok] Модели Gemini по порядку: {', '.join(usable)}")
        return usable
    # Модели, которые у нас стабильно отвечают, — в начало очереди
    for preferred in reversed(PREFERRED_MODELS):
        if preferred in names:
            names.remove(preferred)
            names.insert(0, preferred)
    names = names[:5]
    if not names:  # если список получить не вышло — пробуем известные имена
        names = ["gemini-flash-latest", "gemini-flash-lite-latest"]
    print(f"[ok] Модели Gemini по порядку: {', '.join(names)}")
    return names


_MODELS_CACHE = []


class GeminiDown(RuntimeError):
    """Google перегружен или кончился лимит: другая рубрика не поможет, попробует следующий запуск."""


def ask_gemini(prompt, required_field, images=None, labels=None):
    """Пробует модели по очереди; при перегрузке Google ждёт и повторяет. Возвращает JSON-ответ.
    images — список JPEG (байты): Gemini видит их как «Фото 0», «Фото 1»… (для серии «Тест-драйв»)."""
    if not _MODELS_CACHE:
        _MODELS_CACHE.extend(list_gemini_models())
    models = _MODELS_CACHE
    parts = [{"text": prompt}]
    for i, jpeg in enumerate(images or []):
        label = f" (файл: {labels[i]})" if labels and i < len(labels) and labels[i] else ""
        parts.append({"text": f"Фото {i}{label}:"})
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(jpeg).decode()}})
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
    }
    deadline = time.time() + GEMINI_TIME_BUDGET
    last_error = None
    for round_no in range(1, GEMINI_ROUNDS + 1):
        for model in list(models):
            if time.time() > deadline:
                raise GeminiDown(f"Gemini не ответил вовремя: {last_error}")
            try:
                r = requests.post(f"{GEMINI_API}/models/{model}:generateContent",
                                  params={"key": GEMINI_KEY}, json=body, timeout=120)
                if r.status_code == 404:
                    models.remove(model)
                    raise LookupError(f"модель {model} недоступна")
                if r.status_code == 429:
                    # С 14.12.2026: лимит этой модели исчерпан — до конца запуска к ней не обращаемся,
                    # чтобы не тратить попытки и время впустую.
                    models.remove(model)
                    raise LookupError(f"у модели {model} исчерпан лимит запросов — больше её не трогаем")
                r.raise_for_status()
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                text = re.sub(r"^```(?:json)?|```$", "", text.strip()).strip()
                result = json.loads(text)
                if not isinstance(result, dict) or result.get(required_field) in (None, "", []):  # fit=false — это ответ, а не сбой
                    raise ValueError(f"в ответе нет поля «{required_field}»")
                print(f"[ok] Gemini ({model}) ответил")
                # удачную модель ставим первой для следующих запросов
                models.remove(model)
                models.insert(0, model)
                return result
            except Exception as e:
                last_error = e
                print(f"[!] Gemini {model}, круг {round_no}: {e}")
                time.sleep(GEMINI_PAUSE)
        if not models or round_no == GEMINI_ROUNDS:
            break
        pause = 60
        print(f"[..] Google перегружен — ждём {pause} сек и пробуем снова")
        time.sleep(pause)
    down = last_error is None or isinstance(last_error, (requests.RequestException, LookupError)) and not isinstance(last_error, (KeyError, IndexError, ValueError))
    raise (GeminiDown if down else RuntimeError)(f"Gemini не ответил: {last_error}")


CAPTION_LIMIT = 1024  # лимит Telegram для подписи к фото и альбому


def tg_len(text_html):
    """Сколько символов Telegram насчитает в подписи (без HTML-тегов, эмодзи = 2)."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", text_html))
    return len(plain.encode("utf-16-le")) // 2


def _drop_last_sentence(text):
    """Убирает последнее предложение (или последний пустой абзац)."""
    text = str(text or "").rstrip()
    cut = max(text.rfind(". ", 0, len(text) - 1), text.rfind(".\n", 0, len(text) - 1),
              text.rfind("\n\n"))
    return text[:cut + 1].rstrip() if cut > 0 else ""


SENT = []  # номера вышедших сообщений: по ним лайки и замечания привязываются к посту


def _tg(method, **kwargs):
    # Сначала проверяем связь безобидным getMe (с повторами) и шлём пост по уже открытому соединению:
    # обрыв связи не срывает пост, а сам пост никогда не отправляется повторно вслепую.
    api = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
    for attempt in range(6):
        session = requests.Session()
        try:
            session.get(f"{api}/getMe", timeout=20)
            break
        except requests.RequestException as e:
            print(f"[!] Нет связи с Telegram ({type(e).__name__}), попытка {attempt + 1}")
            time.sleep(10 * (attempt + 1))
    else:
        raise RuntimeError("Нет связи с Telegram")
    data = session.post(f"{api}/{method}", timeout=90, **kwargs).json()
    if data.get("ok") and method.startswith("send") and method != "sendChatAction":
        got = data["result"]
        SENT.extend(m["message_id"] for m in (got if isinstance(got, list) else [got]))
    return data


def send_details(text):
    """Второе сообщение - подробный разбор. Альбом уже в канале, поэтому сбой здесь не отменяет пост (иначе вышел бы дубль)."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", text))
    for payload in ({"text": text, "parse_mode": "HTML"}, {"text": text, "parse_mode": "HTML"}, {"text": plain}):
        try:
            data = _tg("sendMessage", json={"chat_id": TELEGRAM_CHANNEL, "disable_notification": True,
                                            "link_preview_options": {"is_disabled": True}, **payload})
        except Exception as e:
            data = {"description": str(e).replace(TELEGRAM_TOKEN or "\0", "***")}
        if data.get("ok"):
            print("[ok] Подробный разбор опубликован")
            return
        print(f"[!] Разбор не отправился: {data.get('description')}")
        time.sleep(min(int((data.get("parameters") or {}).get("retry_after") or 5), 120) + 1)


ALBUM = 10  # больше Telegram в один альбом не принимает


def send_more_photos(photos, caption=""):
    """Остальные фото поста - альбомами до 10, без звука, у первого подпись, к какому посту они относятся. Пост уже вышел, поэтому сбой здесь его не отменяет (иначе вышел бы дубль)."""
    sent = 0
    for start in range(0, len(photos), ALBUM):
        group = photos[start:start + ALBUM]
        base = {"chat_id": TELEGRAM_CHANNEL, "disable_notification": "true"}
        note = {"caption": caption, "parse_mode": "HTML"} if caption and start == 0 else {}
        for _ in range(4):
            try:
                if len(group) > 1:
                    media = [{"type": "photo", "media": f"attach://p{i}"} for i in range(len(group))]
                    media[0].update(note)
                    data = _tg("sendMediaGroup", data={**base, "media": json.dumps(media)},
                               files={f"p{i}": (f"p{i}.jpg", p[1], "image/jpeg") for i, p in enumerate(group)})
                else:
                    data = _tg("sendPhoto", data={**base, **note}, files={"photo": ("p0.jpg", group[0][1], "image/jpeg")})
            except Exception as e:
                data = {"description": str(e).replace(TELEGRAM_TOKEN or "\0", "***")}
            wait = (data.get("parameters") or {}).get("retry_after")
            if data.get("ok") or not wait:
                break  # повторяем, только если Telegram сам попросил подождать: тогда альбом точно не вышел
            print(f"[..] Telegram просит подождать {wait} сек")
            time.sleep(min(int(wait), 120) + 1)
        if data.get("ok"):
            sent += len(group)
        else:
            print(f"[!] Альбом не отправился ({len(group)} фото): {data.get('description')}")
    if photos:
        print(f"[ok] Ещё фото опубликовано: {sent} из {len(photos)}")


def send_to_telegram(text, photos):
    """До 10 фото — альбом с подписью; 1 фото — фото с подписью. Если Telegram отказал — пробуем одно фото.
    Возвращает, сколько фото вышло: остальные отправляет send_more_photos."""
    attempts = []
    if len(photos) >= 2:
        attempts.append(photos[:ALBUM])
    if photos:
        attempts.append(photos[:1])
    # только текстом пост не выходит (решение пользователя 28.12.2026); не вышло - попробует следующий запуск
    data = {}
    for group in attempts:
        if len(group) >= 2:
            media = [{"type": "photo", "media": f"attach://p{i}"} for i in range(len(group))]
            media[0].update(caption=text, parse_mode="HTML")
            data = _tg("sendMediaGroup", data={"chat_id": TELEGRAM_CHANNEL, "media": json.dumps(media)},
                       files={f"p{i}": (f"p{i}.jpg", b, "image/jpeg") for i, (_, b, _h) in enumerate(group)})
        elif group:
            data = _tg("sendPhoto", data={"chat_id": TELEGRAM_CHANNEL, "caption": text, "parse_mode": "HTML"},
                       files={"photo": ("p0.jpg", group[0][1], "image/jpeg")})
        else:
            data = _tg("sendMessage", json={"chat_id": TELEGRAM_CHANNEL, "text": text, "parse_mode": "HTML",
                                            "link_preview_options": {"is_disabled": True}})
        if data.get("ok"):
            break
        print(f"[!] Telegram отказал ({len(group)} фото): {data.get('description')} — пробую проще")
    if not data.get("ok"):
        raise RuntimeError(f"Telegram ответил ошибкой: {data}")
    print("[ok] Пост опубликован в канале")
    return len(group)


EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF]+")
