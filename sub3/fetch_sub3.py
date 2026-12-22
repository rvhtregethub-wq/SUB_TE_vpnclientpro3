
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

            data["ps"] = flag + "vpnclientpro3✨️@vpnclientpro3"

            encoded = base64.b64encode(
                json.dumps(data, ensure_ascii=False).encode("utf-8")
            ).decode("ascii")

            return "vmess://" + encoded

        parsed = urlsplit(config)
        old_name = unquote(parsed.fragment)

        flags = re.findall(
            r'[\U0001F1E6-\U0001F1FF]{2}',
            old_name
        )
        flag = flags[0] if flags else ""

        new_name = flag + "vpnclientpro3✨️@vpnclientpro3"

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
