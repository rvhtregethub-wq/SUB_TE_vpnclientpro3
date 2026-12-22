
import base64
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote, quote

URLS = [
    "https://raw.githubusercontent.com/splatedk-web/vless-splate-configs-country/refs/heads/main/subscriptions/vless.txt",
    "https://cdn.jsdelivr.net/gh/indelingDanil/MyAppVPN-subs@output/vless.txt",
    "https://raw.githubusercontent.com/kilib1k/Sabkivpnfree/main/subscription.txt",
]

OUTPUT = Path("sub2/vless-socks.txt")
MAX_CONFIGS = 900
MAX_DOWNLOAD_SIZE = 15 * 1024 * 1024

PATTERN = re.compile(r'vless://[^\s"\'<>]+', re.IGNORECASE)
FLAG_PATTERN = re.compile(r'[\U0001F1E6-\U0001F1FF]{2}')

def download(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 VPNCLIENTPRO3"}
    )
    with urllib.request.urlopen(req, timeout=40) as response:
        data = response.read(MAX_DOWNLOAD_SIZE + 1)

    if len(data) > MAX_DOWNLOAD_SIZE:
        raise ValueError("Source too large")

    return data.decode("utf-8", errors="ignore")

def decode_base64(content):
    compact = "".join(content.split())

    if not compact or len(compact) > MAX_DOWNLOAD_SIZE:
        return None

    try:
        padded = compact + "=" * (-len(compact) % 4)
        raw = base64.b64decode(
            padded, altchars=b"-_", validate=True
        )
        decoded = raw.decode("utf-8", errors="ignore")
        return decoded if "://" in decoded else None
    except Exception:
        return None

def extract_vless(content):
    found = []
    queue = [content]
    visited = set()

    for _ in range(5):
        if not queue:
            break

        current = queue.pop(0)

        if current in visited:
            continue

        visited.add(current)

        for link in PATTERN.findall(current):
            link = link.rstrip(".,;)]}")

            if link not in found:
                found.append(link)

        decoded = decode_base64(current)

        if decoded and decoded not in visited:
            queue.append(decoded)

    return found

def rename_config(link):
    parts = urlsplit(link)
    old_name = unquote(parts.fragment)

    match = FLAG_PATTERN.search(old_name)
    flag = match.group(0) if match else "🌐"

    new_name = flag + " @vless_socks"

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        parts.query,
        quote(new_name, safe="")
    ))

def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    all_sources = []

    print("VPNCLIENTPRO3 - VLESS SOCKS SUB")
    print("================================")

    for url in URLS:
        print("\nDownloading:", url)

        try:
            links = extract_vless(download(url))
            print("VLESS found:", len(links))
            all_sources.append(links)

        except Exception as error:
            print("Source failed:", error)
            all_sources.append([])

    selected = []
    seen = set()

    max_length = max(
        (len(items) for items in all_sources),
        default=0
    )

    # انتخاب متنوع از هر سه منبع
    for index in range(max_length):
        for items in all_sources:
            if index >= len(items):
                continue

            link = items[index]
            parts = urlsplit(link)

            # حذف تکراری‌ها با نادیده گرفتن نام
            key = urlunsplit((
                parts.scheme,
                parts.netloc,
                parts.path,
                parts.query,
                ""
            ))

            if key in seen:
                continue

            seen.add(key)
            selected.append(rename_config(link))

            if len(selected) >= MAX_CONFIGS:
                break

        if len(selected) >= MAX_CONFIGS:
            break

    plain = "\n".join(selected)

    encoded = base64.b64encode(
        plain.encode("utf-8")
    ).decode("ascii")

    OUTPUT.write_text(
        encoded + "\n" if encoded else "",
        encoding="utf-8"
    )

    print("\n================================")
    print("Sources:", len(URLS))
    print("Unique:", len(seen))
    print("Selected:", len(selected))
    print("Output:", OUTPUT)
    print("================================")

if __name__ == "__main__":
    main()
