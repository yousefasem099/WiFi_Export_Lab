import csv
import os
import re
import shutil
import string
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

FLAG_FILENAME = "usb_ready.flag"
OUTPUT_FILENAME = "wifi_profiles.csv"


def find_target_folder() -> Path | None:
    """يبحث بسرعة ومباشرة عن المجلد الحاوي لملف الإشارة أينما تغيّر حرف المحرك."""
    candidates: list[Path] = [
        Path(__file__).resolve().parent,
        Path.cwd().resolve(),
    ]

    for letter in string.ascii_uppercase:
        drive_root = Path(f"{letter}:\\")
        if drive_root.exists():
            candidates.append(drive_root / "WiFi_Export_Lab")
            candidates.append(drive_root)

    seen: set[Path] = set()
    for folder in candidates:
        try:
            resolved = folder.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if (resolved / FLAG_FILENAME).is_file():
            return resolved

    return None


def get_saved_profiles() -> list[str]:
    """يستخرج أسماء ملفات تعريف شبكات Wi-Fi المحفوظة."""
    result = subprocess.run(
        ["netsh", "wlan", "show", "profiles"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )
    profiles = []
    for line in result.stdout.splitlines():
        if ":" in line and ("Profile" in line or "ملف" in line):
            _, val = line.split(":", 1)
            name = val.strip()
            if name and name not in profiles:
                profiles.append(name)
    return profiles


def get_wifi_password(profile_name: str, temp_dir: Path) -> str:
    """يستخرج قيمة كلمة المرور عبر تصدير ملف التعريف بصيغة XML وقراءة keyMaterial."""
    safe_name = re.sub(r'[\\/*?:"<>|]', "_", profile_name)
    export_cmd = [
        "netsh",
        "wlan",
        "export",
        "profile",
        f"name={profile_name}",
        f"folder={temp_dir}",
        "key=clear",
    ]
    subprocess.run(
        export_cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )

    xml_files = list(temp_dir.glob("*.xml"))
    if not xml_files:
        return "N/A"

    password = "N/A"
    for xml_path in xml_files:
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for elem in root.iter():
                if elem.tag.endswith("keyMaterial") and elem.text:
                    password = elem.text.strip()
                    break
        except ET.ParseError:
            pass
        finally:
            xml_path.unlink(missing_ok=True)

    if safe_name:
        for leftover in temp_dir.glob("*.xml"):
            leftover.unlink(missing_ok=True)

    return password


def main() -> None:
    target_dir = find_target_folder()
    if target_dir is None:
        return

    output_path = target_dir / OUTPUT_FILENAME
    temp_dir = Path(tempfile.mkdtemp(prefix="wifi_xml_"))

    try:
        rows = []
        for ssid in get_saved_profiles():
            password = get_wifi_password(ssid, temp_dir)
            rows.append([ssid, password])

        with output_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["SSID", "Password"])
            writer.writerows(rows)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()