import hashlib
import json
import pathlib
import shutil
import zipfile

BASE = pathlib.Path(r"D:\AntiGVT\Du-an-ATGVT\taynam-resourcepack")
DL = BASE / "downloads"
CUSTOM = BASE / "custom"
STAGE = BASE / "stage"
OUT_ZIP = BASE / "TayNamSS3-Pack.zip"


def create_custom_templates():
    """Tạo sẵn thư mục khung cho user dễ tự thêm skin vũ khí (lore) & skin boss/quái (tag)."""
    # 1. Khung Weapon/Item Skin (100% vanilla item_model: taynam:<ten_skin>)
    (CUSTOM / "assets" / "taynam" / "items").mkdir(parents=True, exist_ok=True)
    (CUSTOM / "assets" / "taynam" / "models" / "item").mkdir(parents=True, exist_ok=True)
    (CUSTOM / "assets" / "taynam" / "textures" / "item").mkdir(parents=True, exist_ok=True)

    # 2. Khung Boss/Mob Skin chuẩn ETF / OptiFine (.png theo tên/tag)
    (CUSTOM / "assets" / "minecraft" / "optifine" / "random" / "entity" / "zombie").mkdir(parents=True, exist_ok=True)
    (CUSTOM / "assets" / "minecraft" / "optifine" / "random" / "entity" / "warden").mkdir(parents=True, exist_ok=True)

    example_item = CUSTOM / "assets" / "taynam" / "items" / "example_sword.json"
    if not example_item.exists():
        example_item.write_text(
            json.dumps({"model": {"type": "minecraft:model", "model": "taynam:item/example_sword"}}, indent=2) + "\n",
            encoding="utf-8",
        )

    example_model = CUSTOM / "assets" / "taynam" / "models" / "item" / "example_sword.json"
    if not example_model.exists():
        example_model.write_text(
            json.dumps(
                {
                    "parent": "minecraft:item/handheld",
                    "textures": {"layer0": "minecraft:item/iron_sword"},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    etf_zombie = CUSTOM / "assets" / "minecraft" / "optifine" / "random" / "entity" / "zombie" / "zombie.properties"
    if not etf_zombie.exists():
        etf_zombie.write_text(
            "# Mau ETF/OptiFine doi skin Zombie theo ten (bo dau # va them file zombie2.png vao thu muc nay)\n"
            "# skins.1=2\n"
            "# name.1=iregex:.*Tinh Anh.*\n",
            encoding="utf-8",
        )

    etf_warden = CUSTOM / "assets" / "minecraft" / "optifine" / "random" / "entity" / "warden" / "warden.properties"
    if not etf_warden.exists():
        etf_warden.write_text(
            "# Mau ETF/OptiFine doi skin Warden/Boss theo ten (bo dau # va them file warden2.png vao thu muc nay)\n"
            "# skins.1=2\n"
            "# name.1=iregex:.*Boss.*\n",
            encoding="utf-8",
        )

    readme = BASE / "HUONG_DAN_THEM_SKIN.md"
    readme.write_text(
        "# Hướng dẫn thêm Skin Vũ Khí (theo Lore) & Skin Boss/Quái (theo Tag)\n\n"
        "## 1. Thêm Skin Vũ Khí / Vật Phẩm (100% Vanilla, không cần mod)\n"
        "1. Đặt file ảnh `.png` (vd: `kiem_rong.png`) vào:\n"
        "   `custom/assets/taynam/textures/item/kiem_rong.png`\n"
        "2. Tạo model `custom/assets/taynam/models/item/kiem_rong.json`:\n"
        "   ```json\n"
        "   {\"parent\": \"minecraft:item/handheld\", \"textures\": {\"layer0\": \"taynam:item/kiem_rong\"}}\n"
        "   ```\n"
        "   *(Nếu là model 3D từ Blockbench / Blades of Majestica thì chép thẳng file `.json` vào đây.)*\n"
        "3. Tạo file định nghĩa `custom/assets/taynam/items/kiem_rong.json`:\n"
        "   ```json\n"
        "   {\"model\": {\"type\": \"minecraft:model\", \"model\": \"taynam:item/kiem_rong\"}}\n"
        "   ```\n"
        "4. Chạy `python build_pack.py` để đóng gói lại `TayNamSS3-Pack.zip` và push lên GitHub.\n"
        "5. Trong `plugins/TayNamCore/config.yml` (mục `item-skins:`), thêm quy tắc:\n"
        "   ```yaml\n"
        "   kiem_rong:\n"
        "     material: IRON_SWORD\n"
        "     lore-contains: \"Huyết Long\"\n"
        "     item-model: \"taynam:kiem_rong\"\n"
        "   ```\n"
        "   Rồi gõ `/taynamreload` (áp dụng ngay không cần restart)!\n\n"
        "## 2. Thêm Skin Boss / Quái theo Tag (Hỗ trợ cả 2 cách)\n"
        "- **Cách A (ETF / OptiFine — thay thẳng ảnh `.png` của mob):**\n"
        "  Chép file ảnh (`zombie2.png`, `warden2.png`...) vào `custom/assets/minecraft/optifine/random/entity/<loai_mob>/` và sửa file `.properties` tương ứng.\n"
        "- **Cách B (100% Vanilla — gắn model 3D / đầu / giáp theo scoreboard tag trong `TayNamCore`):**\n"
        "  Trong `plugins/TayNamCore/config.yml` (mục `mob-skins:`), thêm quy tắc theo `tag:` của mob (VD `/tag @e[...] add boss_lua`) và chọn `head-item-model` / `display-item-model` + `scale`.\n",
        encoding="utf-8",
    )


def safe_extract_zip(zip_path: pathlib.Path, dest: pathlib.Path, overlays_out: list):
    with zipfile.ZipFile(zip_path, "r") as z:
        if "pack.mcmeta" in z.namelist():
            try:
                meta = json.loads(z.read("pack.mcmeta").decode("utf-8", errors="replace"))
                ov = meta.get("overlays", {}).get("entries", [])
                for entry in ov:
                    overlays_out.append(entry)
            except Exception as e:
                print(f"WARN pack.mcmeta in {zip_path.name}: {e}")

        for info in z.infolist():
            name = info.filename
            if (
                name.startswith("__MACOSX/")
                or name.endswith(".DS_Store")
                or "/.DS_Store" in name
                or name in ("pack.mcmeta", "pack.png", "LICENSE.txt", "NOTICE.txt", "versions.properties")
                or info.is_dir()
            ):
                continue
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)


def build():
    create_custom_templates()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True, exist_ok=True)

    overlays = []
    # Thứ tự ưu tiên từ thấp -> cao (pack sau ghi đè pack trước nếu trùng file)
    order = [
        "stay-true.zip",
        "glowing-glints.zip",
        "low-fire-pack.zip",
        "neofullbright.zip",
        "nofog.zip",
    ]
    for name in order:
        p = DL / name
        if p.exists():
            print(f"Merging {name}...")
            safe_extract_zip(p, STAGE, overlays)
        else:
            print(f"MISSING {name}!")

    # Chép custom/ lên cao nhất
    for src in CUSTOM.rglob("*"):
        if src.is_file():
            rel = src.relative_to(CUSTOM)
            dst = STAGE / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # Deduplicate overlays keeping order
    seen_ov = set()
    clean_overlays = []
    for entry in overlays:
        key = (entry.get("directory"), json.dumps(entry.get("formats")), json.dumps(entry.get("min_format")), json.dumps(entry.get("max_format")))
        if key not in seen_ov and entry.get("directory") and (STAGE / entry["directory"]).exists():
            seen_ov.add(key)
            clean_overlays.append(entry)

    mcmeta = {
        "pack": {
            "pack_format": 84,
            "supported_formats": {"min_inclusive": 15, "max_inclusive": 128},
            "min_format": 15,
            "max_format": 128,
            "description": "§6§lTây Nam SS3 §7| StayTrue + Fullbright + LowFire + NoFog + Outlines",
        },
        "overlays": {"entries": clean_overlays},
    }
    (STAGE / "pack.mcmeta").write_text(json.dumps(mcmeta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Đóng gói file .zip cuối cùng
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    file_count = 0
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        for f in sorted(STAGE.rglob("*")):
            if f.is_file():
                zout.write(f, f.relative_to(STAGE).as_posix())
                file_count += 1

    sha1 = hashlib.sha1(OUT_ZIP.read_bytes()).hexdigest()
    print(f"DONE: {OUT_ZIP} | files={file_count} | overlays={len(clean_overlays)} | size={OUT_ZIP.stat().st_size:,} bytes | sha1={sha1}")


if __name__ == "__main__":
    build()
