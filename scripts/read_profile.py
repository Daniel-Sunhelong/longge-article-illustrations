"""Resolve an article illustration profile using only the Python standard library."""
import argparse
import json
from math import gcd
from pathlib import Path


DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "profile.json"


def canvas(size, field):
    if not isinstance(size, list) or len(size) != 2 or any(
        type(n) is not int or n <= 0 for n in size
    ):
        raise ValueError(f"{field} 需要两个正整数，依次为宽、高")
    width, height = size
    divisor = gcd(width, height)
    return {"width": width, "height": height, "ratio": f"{width // divisor}:{height // divisor}"}


def read_profile(path):
    path = path.expanduser().resolve()
    profile = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(profile, dict):
        raise ValueError("配置文件需要是 JSON 对象")
    result = {}
    for field in ("name", "style", "reference_image", "character_notes", "turnaround_image"):
        value = profile.get(field)
        if field in ("character_notes", "turnaround_image") and value in (None, ""):
            continue
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} 需要填写文本")
        if field in ("name", "style"):
            result[field] = value
        else:
            asset = (path.parent / Path(value).expanduser()).resolve()
            if not asset.is_file():
                raise ValueError(f"{field} 对应的文件不存在：{asset}")
            result[field] = str(asset)
    for field in ("cover_size", "body_size"):
        result[field] = canvas(profile.get(field), field)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    args = parser.parse_args()
    try:
        print(json.dumps(read_profile(args.profile), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
