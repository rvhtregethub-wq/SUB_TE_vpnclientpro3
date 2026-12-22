
import base64
import json
import re
import socket
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, quote, unquote

URLS = [
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub2.txt",
    "https://raw.githubusercontent.com/Pawdroid/Free-servers/refs/heads/main/sub",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/vless",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/ss",
    "https://raw.githubusercontent.com/HosseinKoofi/GO_V2rayCollector/main/mixed_iran.txt",
    "https://raw.githubusercontent.com/10ium/V2Hub3/main/merged_base64",
    "https://raw.githubusercontent.com/10ium/base64-encoder/main/encoded/10ium_mixed_iran.txt",
    "https://raw.githubusercontent.com/Argh94/V2RayAutoConfig/refs/heads/main/configs/Germany.txt",
    "https://raw.githubusercontent.com/Argh94/V2RayAutoConfig/refs/heads/main/configs/Hysteria2.txt",
    "https://raw.githubusercontent.com/liketolivefree/kobabi/main/sub.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/V2RAY_BASE64.txt",
    "https://raw.githubusercontent.com/MhdiTaheri/V2rayCollector_Py/refs/heads/main/sub/Mix/mix.txt",
    "https://raw.githubusercontent.com/ndsphonemy/proxy-sub/refs/heads/main/speed.txt",
]

OUTPUT = Path("sub3/vpnclientpro3.txt")
MAX_CONFIGS = 2200
TIMEOUT = 4
MAX_WORKERS = 80
TAG = "🎁@vpnclientpro3"

try:
    import requests
except ImportError:
    raise SystemExit("Install requests first: pip install requests")

from concurrent.futures import ThreadPoolExecutor, as_completed


def decode_base64(text):
    text = text.strip()
    if not text:
        return ""

    text = re.sub(r"\s+", "", text)
    text += "=" * (-len(text) % 4)

    for decoder in (base64.b64decode, base64.urlsafe_b64decode):
        try:
            result = decoder(text).decode("utf-8", errors="ignore")
            if result:
                return result
        except Exception:
            pass

    return ""


def fetch_sources():
    all_text = []

    for url in URLS:
        try:
            response = requests.get(
                url,
                timeout=20,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            response.raise_for_status()
            content = response.text.strip()

            decoded = decode_base64(content)
            if decoded and "://" in decoded:
                content = decoded

            all_text.append(content)
            print("Downloaded:", url)

        except Exception as error:
            print("Source error:", url, error)

    return "\n".join(all_text)


def extract_configs(text):
    found = []

    # استخراج لینک‌های معمولی
    pattern = r'(?:vless|vmess|trojan|ss|socks|hysteria2|hy2)://[^\s<>"\']+'

    for match in re.findall(pattern, text, flags=re.I):
        found.append(match.strip().rstrip("),;"))

    # اگر کل متن Base64 باشد
    if not found:
        decoded = decode_base64(text)
        if decoded:
            found.extend(
                re.findall(pattern, decoded, flags=re.I)
            )

    return found


def endpoint(config):
    try:
        if config.startswith("vmess://"):
            raw = config[8:].split("#")[0]
            data = json.loads(decode_base64(raw))
            return data.get("add"), int(data.get("port", 0))

        if config.startswith("ss://"):
            body = config[5:].split("#")[0].split("?")[0]

            if "@" not in body:
                decoded = decode_base64(body)
                if "@" in decoded:
                    body = decoded

            if "@" in body:
                server = body.rsplit("@", 1)[1]
                parsed = urlsplit("ss://" + server)
                return parsed.hostname, parsed.port

        parsed = urlsplit(config)
        return parsed.hostname, parsed.port

    except Exception:
        return None, None


def rename_config(config):
    try:
        if config.startswith("vmess://"):
            raw = config[8:].split("#")[0]
            data = json.loads(decode_base64(raw))

            old_name = data.get("ps", "").strip()
            data["ps"] = TAG + (" | " + old_name if old_name else "")

            encoded = base64.b64encode(
                json.dumps(data, ensure_ascii=False).encode()
            ).decode()

            return "vmess://" + encoded

        parsed = urlsplit(config)
        old_name = unquote(parsed.fragment).strip()

        new_name = TAG
        if old_name:
            new_name += " | " + old_name

        return urlunsplit((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.query,
            quote(new_name, safe="")
        ))

    except Exception:
        return config


def tcp_check(config):
    host, port = endpoint(config)

    if not host or not port:
        return False

    try:
        with socket.create_connection(
            (host, port),
            timeout=TIMEOUT
        ):
            return True
    except Exception:
        return False


def main():
    print("Downloading sources...")

    text = fetch_sources()
    configs = extract_configs(text)

    # حذف تکراری‌ها
    unique = list(dict.fromkeys(configs))
    print("Unique configs:", len(unique))

    unique = unique[:MAX_CONFIGS]

    print("Testing TCP connections...")

    good = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        jobs = {
            pool.submit(tcp_check, config): config
            for config in unique
        }

        for job in as_completed(jobs):
            config = jobs[job]

            try:
                if job.result():
                    good.append(rename_config(config))
            except Exception:
                pass

    # حذف تکراری پس از تغییر نام
    good = list(dict.fromkeys(good))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    raw_output = "\n".join(good)

    encoded_output = base64.b64encode(
        raw_output.encode("utf-8")
    ).decode("ascii")

    OUTPUT.write_text(encoded_output, encoding="utf-8")

    print("--------------------------------")
    print("Total extracted:", len(configs))
    print("Unique tested:", len(unique))
    print("TCP reachable:", len(good))
    print("Output:", OUTPUT)
    print("--------------------------------")


if __name__ == "__main__":
    main()
