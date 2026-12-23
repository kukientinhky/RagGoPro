# Phase 1 — Search trước khi sinh câu trả lời

**Trạng thái:** Đang bắt đầu. Đã chạy một thử nghiệm keyword search nhỏ trong terminal; chưa lưu script hay dựng index. Bài kế tiếp: so sánh tra mã chính xác với xếp hạng theo từ khóa.

## Bài 1.1 — `GOLD-0002`

Mở `data/rag_benchmark/data/golden_qa.jsonl`, tìm `GOLD-0002`. Câu hỏi nhắc rõ `confluence:DATA:CONF-DATA-0013`; nhãn `must_cite` cũng trỏ tới trang này. Khi xem ví dụ tay, dùng nhãn để đối chiếu kết quả. Khi chạy search, chỉ lấy mã nếu nó thật sự có trong câu hỏi.

**Bước đang dừng:** chạy từ thư mục gốc để xem tiêu đề trang bằng tra mã:

```bash
python3 - <<'PY'
import json

with open("data/rag_benchmark/data/confluence_pages.jsonl", encoding="utf-8") as pages:
    for line in pages:
        page = json.loads(line)
        if page["page_id"] == "CONF-DATA-0013":
            print(page["title"])
            break
PY
```

Sau đó so sánh hai cách:

1. **Keyword search:** đưa câu hỏi vào xếp hạng cả corpus. Ghi tài liệu top 1 và hạng của tài liệu chuẩn.
2. **Ưu tiên mã khớp chính xác:** nếu query chứa một `page_id` hợp lệ thì ưu tiên trang khớp trong tập được phép; nếu không có mã thì dùng lại keyword search.

Giữ nguyên corpus và chạy với câu gốc, rồi thay phần mã bằng `that page`. Kết quả quan trọng là giải thích vì sao chỉ đổi một chi tiết trong query lại làm hạng thay đổi. Chưa có số đo cho biến thể ưu tiên ID; đó là phần thực hành tiếp theo.

## Kết quả thử đã quan sát

Corpus là **94 trang** thuộc container `confluence:space:DATA`, tạo không muộn hơn `asked_at` chung của các case (`2026-10-29T23:59:59Z`). Các user được chọn có quyền với space này. Các page restriction ngoài container không thuộc corpus thử; đây chưa phải một ACL resolver hay replay nội dung lịch sử.

Cách tính: ghép `title` và `body_markdown`; lowercase, tách từ theo `[a-z0-9]+(?:[-_][a-z0-9]+)*`, giữ mỗi từ một lần. Điểm là tổng `ln((N+1)/(df+1))` cho các từ chung giữa query và tài liệu, với `N` là số trang và `df` là số trang chứa từ. Xếp điểm giảm dần, hòa điểm thì theo `doc_id` tăng dần. Đây là phép so từ khóa có trọng số, chưa phải BM25.

| Case | Có mã trong query? | Hạng tài liệu chuẩn | Top 1 |
|---|---|---:|---|
| `GOLD-0002` | Có | 2 | `CONF-DATA-0005` |
| `GOLD-0002`, thay mã bằng `that page` | Không | 16 | `CONF-DATA-0005` |
| `GOLD-0003` | Không | 42 | `CONF-DATA-0009` |
| `GOLD-0006` | Không | 28 | `CONF-DATA-0009` |
| `GOLD-0007` | Không | 34 | `CONF-DATA-0005` |
| `GOLD-0008` | Có | 2 | `CONF-DATA-0005` |
| `GOLD-0010` | Có | 2 | `CONF-DATA-0005` |

`CONF-DATA-0005` có nhiều từ trùng với câu hỏi `GOLD-0002`, như `changes`, `code` và `stream-ingestor`, dù khác mã. `GOLD-0003` và `GOLD-0006` có cùng câu hỏi nhưng người hỏi và trang chuẩn khác nhau: một retriever chỉ nhận text và dùng cùng corpus sẽ trả cùng thứ tự cho cả hai. Đây là lý do cần đọc case cụ thể trước khi quy mọi điểm thấp cho thuật toán search.

## Sau bài 1.1

- So sánh BM25 với baseline đơn giản, giữ cùng corpus và câu hỏi. Tách nhóm **có mã / không có mã**, rồi mới mở thêm nhóm `multi_hop`, temporal và các nhóm khác.
- Bắt đầu bằng **hạng của trang chuẩn**, **Hit@k** (có ít nhất một tài liệu chuẩn trong top-k) và **Recall@k** (số tài liệu `must_cite` tìm được chia cho số tài liệu cần tìm). Chấm top-k theo `doc_id` duy nhất; các case không có `must_cite` được đánh giá riêng, không gán Recall@k bằng 0 hay 1.
- Đo vi phạm ACL riêng ở ngay đầu ra retriever dùng làm context; sau này mới đo từ chối và tính có căn cứ của câu trả lời. Khi mở rộng khỏi corpus nhỏ, áp dụng quyền theo `asking_user` và `asked_at` cho tất cả phương pháp đem ra so sánh.
- Lưu lại ví dụ tìm đúng và tìm hụt để phase embedding có giả thuyết cụ thể. Nếu điều chỉnh theo benchmark nhiều lần, giữ riêng một tập case để kiểm tra cuối.
