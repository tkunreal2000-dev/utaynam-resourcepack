# Hướng dẫn thêm Skin Vũ Khí (theo Lore) & Skin Boss/Quái (theo Tag)

## 1. Thêm Skin Vũ Khí / Vật Phẩm (100% Vanilla, không cần mod)
1. Đặt file ảnh `.png` (vd: `kiem_rong.png`) vào:
   `custom/assets/taynam/textures/item/kiem_rong.png`
2. Tạo model `custom/assets/taynam/models/item/kiem_rong.json`:
   ```json
   {"parent": "minecraft:item/handheld", "textures": {"layer0": "taynam:item/kiem_rong"}}
   ```
   *(Nếu là model 3D từ Blockbench / Blades of Majestica thì chép thẳng file `.json` vào đây.)*
3. Tạo file định nghĩa `custom/assets/taynam/items/kiem_rong.json`:
   ```json
   {"model": {"type": "minecraft:model", "model": "taynam:item/kiem_rong"}}
   ```
4. Chạy `python build_pack.py` để đóng gói lại `TayNamSS3-Pack.zip` và push lên GitHub.
5. Trong `plugins/TayNamCore/config.yml` (mục `item-skins:`), thêm quy tắc:
   ```yaml
   kiem_rong:
     material: IRON_SWORD
     lore-contains: "Huyết Long"
     item-model: "taynam:kiem_rong"
   ```
   Rồi gõ `/taynamreload` (áp dụng ngay không cần restart)!

## 2. Thêm Skin Boss / Quái theo Tag (Hỗ trợ cả 2 cách)
- **Cách A (ETF / OptiFine — thay thẳng ảnh `.png` của mob):**
  Chép file ảnh (`zombie2.png`, `warden2.png`...) vào `custom/assets/minecraft/optifine/random/entity/<loai_mob>/` và sửa file `.properties` tương ứng.
- **Cách B (100% Vanilla — gắn model 3D / đầu / giáp theo scoreboard tag trong `TayNamCore`):**
  Trong `plugins/TayNamCore/config.yml` (mục `mob-skins:`), thêm quy tắc theo `tag:` của mob (VD `/tag @e[...] add boss_lua`) và chọn `head-item-model` / `display-item-model` + `scale`.
