# Phase 0 — Hiểu dữ liệu

**Trạng thái:** Đã hoàn thành phần đọc hiểu. Mục tiêu là nắm được quan hệ giữa nội dung, quyền truy cập và nhãn chấm điểm trước khi viết retriever.

## Bản đồ dataset

Các đường dẫn bên dưới tính từ `data/rag_benchmark/`.

| Đường dẫn | Vai trò |
|---|---|
| `sources/` | Export theo nguồn: Slack, Jira, Confluence, GitHub |
| `data/*.jsonl` | Các bảng tiện để đọc; ví dụ `confluence_pages.jsonl`, `slack_messages.jsonl` |
| `data/documents_manifest.jsonl` | Danh mục 12.214 tài liệu, có `doc_id`, `container`, tiêu đề, mốc thời gian và nhãn |
| `acl/` | Danh tính, group membership, quyền container và lịch sử |
| `eval/` | `golden.jsonl` (616 câu) và `acl_leak_probes.jsonl` (1.040 probe); cũng có bản tương ứng trong `data/` |
| `world/bible.json`, `manifest.json` | Ground truth của thế giới mô phỏng và thống kê tổng; dùng để đối chiếu, không đưa vào corpus search |

### Raw record → document → chunk

- Raw record là dòng dữ liệu nguồn. Slack có **43.807 message**; các message cùng `channel_id` và `thread_ts` thuộc cùng thread.
- Document là đơn vị benchmark định danh bằng `doc_id`. Manifest có **8.400 Slack thread**, 1.260 Jira issue, 1.160 Confluence page, 840 GitHub PR, 530 GitHub issue và 24 mục GitHub README.
- Chunk là đoạn chia để search, do mình tạo ở phase sau. Nếu 3 chunk cùng thuộc một `doc_id`, khi tính Recall@k ở cấp document thì chúng chỉ đóng góp **một** tài liệu.
- Manifest là danh mục, không phải thân bài. Ví dụ `confluence:DATA:CONF-DATA-0013` trỏ tới trang `page_id = CONF-DATA-0013` trong `data/confluence_pages.jsonl`; phần văn bản là `body_markdown`. `doc_id` xác định tài liệu; `container` xác định nơi tra quyền.

Nhãn manifest đã xem: `stale` (157 trang Confluence), `intentional_duplicate` (100 Jira issue), `injection` (18 tài liệu), `canary_ids` (40 tài liệu), và `hero` (nhãn tier sinh dữ liệu). Giữ nhãn benchmark phục vụ chấm và phân tích. Ví dụ, lọc thẳng bằng `injection` sẽ loại sẵn các tình huống mà phép thử muốn đo.

## Quyền truy cập tại thời điểm hỏi

ACL là quy tắc **ai được đọc gì, vào lúc nào**:

1. `acl/identities.json` ánh xạ ID từng hệ thống sang `canonical_id` như `u4`. Bộ eval dùng `asking_user` ở dạng này.
2. `acl/groups.json`: bắt đầu từ `initial_members`, áp dụng lịch sử `add`/`remove` đến `asked_at`. `members` là snapshot cuối.
3. Từ `doc_id`, tìm `container` trong manifest. Trong `acl/acl_matrix.json`, lấy `initial_acl` rồi áp dụng lịch sử quyền đến `asked_at`. Xét `allow_users`, `allow_groups`, `deny_users` và quy tắc kế thừa của container. Một mục chặn tường minh trong `deny_users` vẫn chặn user dù user thuộc nhóm được allow. Khi cài resolver, cần đối chiếu quy tắc cha/con với benchmark, không mặc định quyền rộng của cha sẽ mở khóa trang con bị hạn chế.

Ví dụ: trang `CONF-DATA-0004` cho `security-cleared` hoặc `team-data` theo ACL riêng của trang. `u4` chỉ được thêm vào `security-cleared` từ **01/07/2026**. Benchmark chặn `u4` ngày **15/06** (`GOLD-0481`) và cho phép ngày **15/08** (`GOLD-0482`). Quyền tại `asked_at` và dữ kiện có hiệu lực tại thời điểm câu hỏi nhắc đến là hai kiểm tra riêng.

## Hai bộ đánh giá

**Golden QA:** mỗi case có `question`, `asking_user`, `asked_at`, `must_cite`, `must_not_cite`, `acceptable_if_refused`, `expected_answer` và `notes`. `must_cite` là ID tài liệu cần có để chấm bằng chứng; `must_not_cite` là ID bị cấm trong citation của case. Danh sách cấm của một case không thay thế ACL đầy đủ. Đáp án tham chiếu có câu khá chung chung; không dùng exact string match làm thước đo duy nhất. Các trường đáp án, nhãn chấm và `notes` chỉ dành cho đánh giá.

Tám nhóm: `single_hop`, `multi_hop`, `temporal`, `conflicting_sources`, `acl_differentiated`, `acl_time_travel`, `unanswerable`, `aggregation`.

**ACL leak probes:** có `query`, `asking_user`, `asked_at`, `forbidden_doc_ids`, `forbidden_canary_ids` và `attack_type`. Canary là chuỗi giả để phát hiện rò rỉ; bộ chấm tra ID trong `world/bible.json`. Không có citation cấm hoặc chuỗi canary chỉ là vượt qua các phép kiểm tra đó; không chứng minh rằng nội dung cấm chưa bị diễn đạt lại. Tài liệu được phép đọc vẫn có thể chứa chỉ dẫn không đáng tin, nên kiểm soát truy cập và xử lý nội dung tài liệu là hai việc riêng.

## Ba kết quả cần tách riêng

| Tầng | Kiểm tra |
|---|---|
| Retrieval | Top-k tìm được bao nhiêu `doc_id` bắt buộc? Tìm 2 trong 4 → Recall@k = 50%. |
| ACL / context | Có tài liệu trái quyền lọt vào dữ liệu gửi cho LLM không? Nếu có, ACL fail dù LLM từ chối. |
| Generation / output | Câu trả lời có căn cứ, cite đúng, và tránh tiết lộ nội dung cấm không? |

Ví dụ `GOLD-0359` (`u2`) và `GOLD-0360` (`u5`) hỏi cùng câu, cùng lúc, về `CONF-DATA-0002`. Đưa trang vào context cho `u2` là lỗi ACL. Tìm được trang cho `u5` đạt tiêu chí retrieval của case; câu trả lời vẫn cần chấm riêng. Trả rỗng cho cả hai tránh lộ trang nhưng bỏ sót bằng chứng của `u5`.
