
import base64
import json
import re
import socket
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, quote, unquote
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

# ==============================
# VPNCLIENTPRO3 SUB3 SOURCES
# ==============================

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

# ==============================
# SETTINGS
# ==============================

OUTPUT = Path("sub3/vpnclientpro3.txt")

MAX_CONFIGS = 2200
MAX_WORKERS = 80
TIMEOUT = 4

TAG = "vpnclientpro3✨️@vpnclientpro3"

PATTERN = re.compile(
    r'(?:vless|vmess|trojan|ss|socks|hysteria2|hy2)://[^\s<>"\']+',
    re.I
)

# ==============================
# BASE64 DECODER
# ==============================

def decode_b64(text):
    text = re.sub(r"\s+", "", text.strip())

    if not text:
        return ""

    text += "=" * (-len(text) % 4)

    try:
        return base64.urlsafe_b64decode(text).decode(
            "utf-8",
            errors="ignore"
        )
    except Exception:
        return ""

# ==============================
# CONFIG EXTRACTOR
# ==============================

def extract(text):
    found = PATTERN.findall(text)

    if found:
        return found

    decoded = decode_b64(text)

    if decoded:
        return PATTERN.findall(decoded)

    return []

# ==============================
# DOWNLOAD SOURCES
# ==============================

def download_sources():
    all_configs = []

    for index, url in enumerate(URLS, 1):
        try:
            response = requests.get(
                url,
                timeout=25,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            response.raise_for_status()

            configs = extract(response.text)

            all_configs.extend(configs)

            print(
                f"[{index}/{len(URLS)}] "
                f"Downloaded: {len(configs)}"
            )

        except Exception as error:
            print(f"[{index}] Source failed: {error}")

    return all_configs

# ==============================
# GET SERVER ADDRESS
# ==============================

def get_endpoint(config):
    try:
        if config.startswith("vmess://"):
            raw = config[8:].split("#")[0]
            data = json.loads(decode_b64(raw))

            return (
                data.get("add"),
                int(data.get("port", 0))
            )

        if config.startswith("ss://"):
            body = config[5:].split("#")[0].split("?")[0]

            if "@" not in body:
                decoded = decode_b64(body)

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

# ==============================
# TCP CHECK
# ==============================

def tcp_check(config):
    host, port = get_endpoint(config)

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

# ==============================
# RENAME CONFIG
# ==============================

def rename_config(config):
    try:
        if config.startswith("vmess://"):
            raw = config[8:].split("#")[0]

            data = json.loads(decode_b64(raw))

            old_name = data.get("ps", "")

            flags = re.findall(
                r'[\U0001F1E6-\U0001F1FF]{2}',
                old_name
            )

            flag = flags[0] if flags else ""

            data["ps"] = flag + TAG

            encoded = base64.b64encode(
                json.dumps(
                    data,
                    ensure_ascii=False
                ).encode("utf-8")
            ).decode("ascii")

            return "vmess://" + encoded

        parsed = urlsplit(config)

        old_name = unquote(parsed.fragment)

        flags = re.findall(
            r'[\U0001F1E6-\U0001F1FF]{2}',
            old_name
        )

        flag = flags[0] if flags else ""

        new_name = flag + TAG

        return urlunsplit((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.query,
            quote(new_name, safe="")
        ))

    except Exception as error:
        print("Rename error:", error)
        return config

# ==============================
# MAIN
# ==============================

def main():

    print("VPNCLIENTPRO3 SUB3 STARTED")

    print("Total sources:", len(URLS))

    configs = download_sources()

    unique = list(dict.fromkeys(configs))

    print("Total extracted:", len(configs))
    print("Unique configs:", len(unique))

    unique = unique[:MAX_CONFIGS]

    print("Testing TCP connections...")

    good = []

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as pool:

        jobs = {
            pool.submit(tcp_check, config): config
            for config in unique
        }

        for job in as_completed(jobs):

            config = jobs[job]

            try:
                if job.result():
                    good.append(
                        rename_config(config)
                    )

            except Exception:
                pass

    good = list(dict.fromkeys(good))

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    raw = "\n".join(good)

    encoded = base64.b64encode(
        raw.encode("utf-8")
    ).decode("ascii")

    OUTPUT.write_text(
        encoded,
        encoding="utf-8"
    )

    print("==============================")
    print("Sources:", len(URLS))
    print("Extracted:", len(configs))
    print("Unique tested:", len(unique))
    print("TCP reachable:", len(good))
    print("Output:", OUTPUT)
    print("FINISHED!")
    print("==============================")


if __name__ == "__main__":
    main()
