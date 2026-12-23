# Nhật ký học Permission-Aware RAG

## Mục tiêu

Dùng một dataset doanh nghiệp mô phỏng để hiểu từng phần của RAG qua thí nghiệm: search tìm được gì, embedding cải thiện trường hợp nào, khi nào cần quan hệ giữa tài liệu, và làm sao phân biệt lỗi retrieval với câu trả lời LLM bịa. Mục tiêu là học và giải thích được kết quả. Không có deadline phải dựng ngay một chatbot hay chọn stack production.

Làm từng bước nhỏ: **giả thuyết → thay đổi một biến → đo → xem case sai → kết luận**. Khi hướng dẫn, ưu tiên ví dụ từ dataset, giải thích điều sẽ quan sát rồi mới tăng độ phức tạp.

## Đọc theo thứ tự

| Phase | Tài liệu | Trạng thái |
|---|---|---|
| 0 — Hiểu dataset và ground truth | [00-hieu-du-lieu.md](00-hieu-du-lieu.md) | Đã học xong |
| 1 — Search và đánh giá retrieval-only | [01-retrieval-baseline.md](01-retrieval-baseline.md) | Đang bắt đầu: có kết quả keyword search thử; bước kế tiếp là thực hành tra mã và so sánh |
| 2 — Embedding và chunking | [02-05-lo-trinh.md](02-05-lo-trinh.md#phase-2--embedding-và-chunking) | Chưa bắt đầu |
| 3 — Các biến thể RAG, gồm GraphRAG | [02-05-lo-trinh.md](02-05-lo-trinh.md#phase-3--các-biến-thể-rag) | Chưa bắt đầu |
| 4 — Đánh giá câu trả lời với RAGAS | [02-05-lo-trinh.md](02-05-lo-trinh.md#phase-4--đánh-giá-câu-trả-lời) | Chưa bắt đầu |
| 5 — Quan sát hệ thống với Langfuse | [02-05-lo-trinh.md](02-05-lo-trinh.md#phase-5--observability) | Chưa bắt đầu |

## Trạng thái workspace

- Dataset công khai: [DevLCodes/permission-aware-enterprise-rag-benchmark](https://huggingface.co/datasets/DevLCodes/permission-aware-enterprise-rag-benchmark). Là dữ liệu tổng hợp tải sẵn, không cần tài khoản Slack, Jira, Confluence, GitHub hay token Hugging Face để tải.
- `downloadData.py` tải dataset vào `data/rag_benchmark/`. Đã chạy thành công trong workspace này: 813 file, khoảng 94 MB trên đĩa. `.venv/` và `data/` được bỏ qua trong Git, nên bản clone mới có thể chưa có chúng.
- Nếu cần tải lại: dùng môi trường Python có `huggingface_hub` và chạy `python downloadData.py` từ thư mục gốc. Workspace hiện tại dùng `.venv/bin/python downloadData.py`. Bài thực hành search đầu tiên chỉ cần Python chuẩn và dữ liệu đã tải.
- Chưa có pipeline RAG, vector DB hay script search lưu trong repo. Các phép thử trước đây chạy trực tiếp trong terminal. Chưa chọn Go hay Python cho phần triển khai chính; ví dụ hiện tại dùng Python để đọc JSONL nhanh.
- Việc môi trường đã xử lý: gỡ khai báo `opencode-hive` khỏi config OpenCode global do plugin V1 không tương thích server V2. Việc này không liên quan tới pipeline RAG.

## Tiếp tục ở session mới

Có thể gửi agent:

> Đọc `docs/README.md` để biết tôi đang dừng ở đâu, rồi mở file phase tương ứng. Hiện tại, tiếp tục ở `docs/01-retrieval-baseline.md`: bài tra mã vs keyword search với `GOLD-0002`. Hướng dẫn từng bước và giải thích kết quả cùng tôi trước khi qua BM25 hay embedding.
>
> Khi tôi học xong một bài hoặc một phase, hãy **chỉnh sửa trực tiếp các file trong `docs/`**: ghi lại những gì đã học, thí nghiệm nào thực sự đã chạy, kết quả và câu hỏi còn mở. Cập nhật trạng thái trong `docs/README.md` và bổ sung lộ trình tiếp theo dựa trên kết quả vừa học: mục tiêu, bài thực hành cụ thể và cách biết đã hoàn thành. Nếu phase tiếp theo chưa có tài liệu, tạo file mới trong `docs/` và liên kết từ `docs/README.md`. Cập nhật luôn điểm bắt đầu cho session mới để lần sau tôi có thể tiếp tục đúng chỗ.

Với mỗi thí nghiệm đã chạy, ghi corpus, câu hỏi, phương pháp, metric và một ví dụ tìm hụt nếu có. Phân biệt kết quả đã quan sát với việc dự định làm.
