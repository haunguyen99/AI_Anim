# Hồ sơ art: [tên game]

Chỗ nào chưa biết thì để `[CHƯA CHỐT]`, đừng đoán.

## Game
- Thể loại, lối chơi một câu: [CHƯA CHỐT]
- Người chơi chính: [CHƯA CHỐT]
- Nền tảng, engine: [CHƯA CHỐT]

## Style
- Ba từ mô tả: [CHƯA CHỐT]
- Độ bóng, chất liệu: [CHƯA CHỐT]
- Viền: [có / không, màu, độ dày]
- Ánh sáng, góc nhìn: [CHƯA CHỐT]
- Ảnh chuẩn để so (đường dẫn): [CHƯA CHỐT]
- Tránh: [CHƯA CHỐT]

## Màu
| Vai trò | Mã |
|---|---|
| Nút chính | |
| Nút phụ | |
| Cảnh báo, thoát | |
| Nền màn chơi | |

## Chữ
- Font và file: [CHƯA CHỐT]
- Bậc cỡ chữ, stroke: [CHƯA CHỐT]

## File và công cụ
- File FigCraft (`.figcraft`), page được phép sửa: [CHƯA CHỐT]
- Có được tự lưu file FigCraft không: [CHƯA CHỐT]
- Nơi lưu bản gốc, nơi xuất: [CHƯA CHỐT]
- Gen ảnh bằng: [CHƯA CHỐT] (không ghi key)
- Tách nền, phóng to, viền: MCP `art-tools` (`http://192.168.11.181:8790`), hoặc [công cụ khác]
- Sửa tay (Photoshop, Aseprite...): [CHƯA CHỐT]

## Đã chốt, đã bác
- [ngày] [điều đã chốt hoặc đã bác, vì sao]

## Thông số cho script
`check_assets.py` đọc khối này. Bỏ trống `name_pattern` hoặc `sizes` thì không kiểm mục đó.

```json
{
  "screen": [1080, 1920],
  "size_multiple": 4,
  "name_pattern": "^[A-Z][A-Za-z0-9]*_[A-Z][A-Za-z0-9]*$",
  "backgrounds": ["#FFFFFF", "#1C1A21", "#808080"],
  "sizes": {}
}
```

- `size_multiple`: cạnh ảnh phải chia hết cho số này. Đặt 1 để không kiểm.
- `backgrounds`: nên thay màu thứ ba bằng màu nền thật trong game.
- `sizes`: cỡ khung theo đầu tên file, ví dụ `{"Booster_": [256, 256], "Nav_": [176, 176]}`.
