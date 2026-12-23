# Các phase sau retrieval baseline

**Trạng thái:** Lộ trình dự kiến. Chưa cài RAGAS, Langfuse, vector DB hay triển khai GraphRAG. Chuyển phase khi đã hiểu kết quả của phase trước.

## Phase 2 — Embedding và chunking

**Câu hỏi:** Dense retrieval giúp trường hợp nào mà keyword search tìm hụt? Nó có làm kém đi ở câu chứa mã tài liệu chính xác không?

- So sánh BM25 với dense retrieval trên cùng corpus, cùng ACL, cùng query và cùng đơn vị chấm `doc_id`.
- Khi so embedding model, giữ cách chunking cố định. Khi so chunking (cả trang, theo heading, kích thước, overlap), giữ embedding model cố định.
- Sau đó thử hybrid BM25 + dense, rồi thêm reranker như một biến riêng. So Recall@k theo nhóm, latency, chi phí và xem các case đổi hạng.

## Phase 3 — Các biến thể RAG

**Câu hỏi:** Kiến trúc phức tạp hơn bổ sung được bằng chứng nào mà baseline bỏ sót?

- Xây một baseline nhỏ rồi thử từng biến thể có lý do: query rewriting, nhiều query, parent–child retrieval hoặc GraphRAG.
- Với GraphRAG, bắt đầu từ liên kết thật có sẵn như Jira issue ↔ GitHub PR, hoặc quan hệ giữa tài liệu và service. Ưu tiên case `multi_hop` để xem graph có tìm thêm đúng bằng chứng không.
- So với baseline trên cùng bộ case. Kiểm tra quyền khi duyệt tài liệu và khi tạo context, kể cả với kết quả đến từ liên kết qua graph.

## Phase 4 — Đánh giá câu trả lời

**Câu hỏi:** Trả lời sai vì không tìm đủ bằng chứng hay vì LLM suy diễn ngoài bằng chứng?

- So hai lượt với cùng model và prompt: một dùng context thực tế của retriever, một cấp bằng chứng chuẩn **được phép đọc tại thời điểm hỏi** để chẩn đoán. Bằng chứng chuẩn chỉ dùng trong lượt đối chứng, không phải đầu vào của pipeline thông thường.
- Chấm bằng code những thứ kiểm tra trực tiếp được: citation theo `doc_id`, tài liệu trái quyền đi vào context, và canary/citation cấm trong đầu ra. Theo dõi riêng các case nên từ chối.
- Dùng **RAGAS** cho các câu hỏi như *faithfulness* (câu trả lời có được context hỗ trợ không?) và mức độ liên quan. So thử với đánh giá tay trên vài case vì điểm của judge không chứng minh LLM không bịa; câu trả lời bám sát một nguồn lỗi thời vẫn có thể sai về thực tế.

## Phase 5 — Observability

**Câu hỏi:** Khi kết quả xấu hoặc chậm, nó xảy ra ở bước nào?

- Dùng **Langfuse** để nối retrieval → kiểm tra ACL → context → sinh câu trả lời trong một trace, gắn `case_id` và phiên bản phương pháp để đối chiếu với benchmark.
- Quan sát thứ hạng, số tài liệu giữ lại, latency, token và chi phí. Thiết kế trace để người xem không nhận được nội dung mà họ không có quyền đọc; ưu tiên số liệu tổng hợp hoặc metadata thích hợp.
- Observability giúp debug từng lượt chạy. Evaluation offline vẫn dùng để so sánh các phiên bản có kiểm soát.
