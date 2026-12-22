
import base64
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote, quote

URLS = [
    "https://raw.githubusercontent.com/mani-moh/pattn/master/subs/lite500.txt",
    "https://raw.githubusercontent.com/mani-moh/pattn/master/subs/top100.txt",
    "https://raw.githubusercontent.com/Andrejewild/happ-v2rayng-configs/main/sub.txt",
    "https://raw.githubusercontent.com/grisha-seleznev/free-vless-keys-russia/main/sub.txt",
    "https://raw.githubusercontent.com/mani-moh/pattn/master/subs/categories/iran-optimized.txt",
]

OUTPUT = Path("v2rayng.txt")
MAX_CONFIGS = 1000
MAX_DOWNLOAD_SIZE = 10 * 1024 * 1024

PATTERN = re.compile(
    r'(?:vless|vmess|trojan|ss)://[^\s"\'<>]+',
    re.IGNORECASE
)

def download(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 VPNCLIENTPRO3"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read(MAX_DOWNLOAD_SIZE + 1)

    if len(data) > MAX_DOWNLOAD_SIZE:
        raise ValueError("Source too large")

    return data.decode("utf-8", errors="ignore")

def decode_base64(text):
    text = "".join(text.split())

    if not text or len(text) > MAX_DOWNLOAD_SIZE:
        return None

    try:
        padded = text + "=" * (-len(text) % 4)
        decoded = base64.b64decode(
            padded, altchars=b"-_", validate=True
        )
        return decoded.decode("utf-8", errors="ignore")
    except Exception:
        return None

def extract_links(content):
    found = []
    queue = [content]
    visited = set()

    while queue and len(visited) < 10:
        current = queue.pop(0)

        if current in visited:
            continue

        visited.add(current)

        for link in PATTERN.findall(current):
            link = link.rstrip(".,;)]}")
            if link not in found:
                found.append(link)

        decoded = decode_base64(current)

        if decoded and decoded != current:
            queue.append(decoded)

    return found

def rename_config(link):
    try:
        parts = urlsplit(link)
        scheme = parts.scheme.lower()

        if scheme == "vmess":
            raw = link[8:].strip()
            raw += "=" * (-len(raw) % 4)

            data = base64.urlsafe_b64decode(raw)
            import json
            config = json.loads(data.decode("utf-8"))

            old_name = str(config.get("ps", ""))
            flag = re.search(
                r'[\U0001F1E6-\U0001F1FF]{2}',
                old_name
            )

            country_flag = flag.group(0) if flag else "🌐"

            config["ps"] = (
                country_flag + " VPNCLIENTPRO3 | @vpnclientpro3"
            )

            encoded = base64.urlsafe_b64encode(
                json.dumps(
                    config, ensure_ascii=False,
                    separators=(",", ":")
                ).encode("utf-8")
            ).decode("ascii")

            return "vmess://" + encoded.rstrip("=")

        old_name = unquote(parts.fragment)

        flag = re.search(
            r'[\U0001F1E6-\U0001F1FF]{2}',
            old_name
        )

        country_flag = flag.group(0) if flag else "🌐"

        new_name = (
            country_flag + " VPNCLIENTPRO3 | @vpnclientpro3"
        )

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            parts.path,
            parts.query,
            quote(new_name, safe="")
        ))

    except Exception:
        return link

def main():
    all_sources = []

    print("VPNCLIENTPRO3 V2RAY SUB")
    print("========================")

    for url in URLS:
        print("\nDownloading:", url)

        try:
            links = extract_links(download(url))
            print("Found:", len(links))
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

    for index in range(max_length):
        for items in all_sources:
            if index >= len(items):
                continue

            link = items[index]

            if link in seen:
                continue

            seen.add(link)
            selected.append(rename_config(link))

            if len(selected) >= MAX_CONFIGS:
                break

        if len(selected) >= MAX_CONFIGS:
            break

    plain_text = "\n".join(selected)

    encoded = base64.b64encode(
        plain_text.encode("utf-8")
    ).decode("ascii")

    OUTPUT.write_text(
        encoded + "\n" if encoded else "",
        encoding="utf-8"
    )

    print("\n========================")
    print("Selected:", len(selected))
    print("Output:", OUTPUT)
    print("========================")

if __name__ == "__main__":
    main()
