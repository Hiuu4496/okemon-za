import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

# Thư mục lưu ảnh
SPRITES_DIR = "sprites"
os.makedirs(SPRITES_DIR, exist_ok=True)

# Đọc danh sách natId từ file index.html
def extract_nat_ids(html_path="index.html"):
    if not os.path.exists(html_path):
        print(f"Không tìm thấy file {html_path}. Vui lòng đặt script cùng thư mục với index.html.")
        return set()
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    # Tìm tất cả các số ID trong NAT_ID_BY_NAME
    match = re.search(r"const NAT_ID_BY_NAME = \{(.*?)\};", content, re.DOTALL)
    if not match:
        return {25}
    ids = set(int(x) for x in re.findall(r":\s*(\d+)", match.group(1)))
    ids.add(25)  # Đảm bảo luôn có Pikachu làm icon mặc định
    return sorted(ids)

def download_sprite(nat_id):
    url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{nat_id}.png"
    save_path = os.path.join(SPRITES_DIR, f"{nat_id}.png")
    if os.path.exists(save_path):
        return nat_id, "Đã có sẵn"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp, open(save_path, "wb") as out:
            out.write(resp.read())
        return nat_id, "Thành công"
    except Exception as e:
        return nat_id, f"Lỗi: {e}"

if __name__ == "__main__":
    nat_ids = extract_nat_ids()
    if not nat_ids:
        exit(1)
    print(f"Tìm thấy {len(nat_ids)} ảnh Pokémon cần tải. Bắt đầu tải vào thư mục '{SPRITES_DIR}/'...")
    
    success_count = 0
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(download_sprite, nid): nid for nid in nat_ids}
        for future in as_completed(futures):
            nid, status = future.result()
            if status in ("Thành công", "Đã có sẵn"):
                success_count += 1
            else:
                print(f"ID {nid}: {status}")
                
    print(f"Hoàn tất! Đã tải/kiểm tra {success_count}/{len(nat_ids)} ảnh.")