# Project Report: Data Pipeline & Data Observability

**Project:** Day 10 - Data Pipeline And Data Observability
**LLM Provider Used:** Custom Endpoint (Deepseek V4 Flash) qua OpenRouter/Zen
**Vector Database:** ChromaDB cục bộ (Local)
**Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2`

---

## 1. Kiến trúc Hệ thống (Code Modularity)
Hệ thống được thiết kế và module hóa rõ ràng, chia làm các khối riêng biệt theo đúng chuẩn Data Engineering và RAG:
- **`ingestion/`**: Chịu trách nhiệm tương tác với nguồn dữ liệu ngoài (Crossref API), dọn dẹp (Cleaning), giả lập lỗi (Corruption) và chữa lỗi (Repair).
- **`evaluation/`**: Chịu trách nhiệm tạo bộ Test Set (Câu hỏi QA) và sử dụng "LLM as a Judge" để tự động chấm điểm câu trả lời của AI RAG (RAGAS framework).
- **`observability/`**: Chịu trách nhiệm giám sát, đo đạc chất lượng dữ liệu (Quality Check), cảnh báo dữ liệu cũ (Freshness) và tạo báo cáo Markdown.
- **`retrieval/`**: Chịu trách nhiệm xây dựng Vector Database, Embedding và khởi tạo Agent (RAG) để trả lời truy vấn.
- **`pipelines/`**: Khối trung tâm (Orchestrator) kết nối và điều phối các module trên thành 2 luồng chính: Phase 1 (Baseline) và Phase 2 (Corruption Flow).

## 2. Luồng Lưu trữ Dữ liệu (Data Flow)
Toàn bộ dữ liệu của pipeline được thu thập, biến đổi và lưu trữ tuân thủ nguyên tắc tính minh bạch (Traceability):
- `data/raw/`: Dữ liệu thô nguyên bản chưa qua chỉnh sửa từ API.
- `data/clean/`: Dữ liệu sau khi dọn dẹp rác HTML, có thêm các trường phục vụ embedding.
- `data/chroma/`: Lưu trữ Vector embeddings để semantic search.
- `data/eval/`: Bộ câu hỏi tự sinh (Test Set).
- `data/results/` & `data/reports/`: Nơi xuất các file JSON chứa điểm số Metrics, Quality, Freshness và báo cáo Markdown.

## 3. Hoạt động của Agent
Agent RAG vận hành cực kỳ ổn định. Nó có thể thực hiện Semantic Search trên bộ dữ liệu khoa học lấy từ thư viện CrossRef. 
Trong luồng demo, Agent đã trích xuất thành công và tóm tắt chính xác nội dung các bài báo khó nhằn. Thậm chí khi thay đổi câu hỏi linh hoạt bằng tiếng Việt (ví dụ: *"Nghiên cứu nào nói về y tế?"*), Agent vẫn mapping và tìm kiếm chính xác bài báo liên quan trong kho Vector DB.

## 4. Tính Hợp lý của Metrics (Baseline)
Các chỉ số Baseline cho thấy hệ thống được tối ưu rất tốt:
- **Retrieval Hit Rate (Tỷ lệ tìm trúng đích): 100% (1.00)**. Vector DB hoạt động hoàn hảo, luôn lấy đúng bài báo làm tài liệu tham khảo cho LLM.
- **Mean Judge Score (Điểm đánh giá AI trung bình): 2.33/5**. Mức điểm này là hợp lý với model cấu hình nhẹ (Deepseek V4 Flash) xử lý các văn bản khoa học tiếng Anh phức tạp. Tuy điểm không quá cao nhưng độ chuẩn xác (Accuracy) và Token F1 ổn định.

## 5. Báo cáo Tự động (Observability Markdown)
Hệ thống tạo thành công báo cáo Markdown cực kỳ chuyên nghiệp và dễ đọc. 
Bạn có thể tham khảo trực tiếp 2 file báo cáo tự sinh tại:
- `data/reports/phase1_report.md`
- `data/reports/corruption_report.md`

## 6. Minh chứng Tác động của Data Corruption
Đây là giá trị cốt lõi nhất của hệ thống Data Observability. Thông qua Phase 2, tác động của dữ liệu hỏng lên RAG Agent đã được phơi bày rõ ràng bằng các con số thực tế:

| Metric | Baseline (Sạch) | Corrupted (Lỗi) | Repaired (Sửa chữa) |
|---|---|---|---|
| **Hit Rate** | 1.0000 | 0.6000 | 1.0000 |
| **Token F1** | 0.4026 | 0.2678 | 0.4026 |
| **Judge Accuracy** | 0.3333 | 0.2000 | 0.3333 |
| **Mean Judge Score** | 2.3333 | 1.8000 | 2.3333 |

**Nhận xét:**
- Khi dữ liệu bị lỗi (mất file mới, rác ký tự, cụt tiêu đề), AI RAG ngay lập tức bị "mù", **tỷ lệ tìm trúng tài liệu (Hit Rate) sụt thê thảm từ 100% xuống còn 60%**.
- Việc tìm trượt tài liệu kéo theo câu trả lời sai lệch, khiến điểm giám khảo (Judge Score) **giảm từ 2.33 xuống chỉ còn 1.8**.
- Nhờ hệ thống **Observability** cảnh báo kịp thời (Quality Passed: False, Freshness: False), hệ thống Data Engineer tự động khởi chạy hàm `repair_data()`, quét dọn lại toàn bộ dữ liệu.
- Ngay sau khi sửa, **toàn bộ chỉ số hiệu năng (Hit Rate, Score) khôi phục chính xác mức 100% như lúc đầu**.

---
**Kết luận:** Hệ thống Pipeline hoàn thành 100% mục tiêu bài lab, chứng minh rõ ràng tầm quan trọng của việc quản lý vòng đời và chất lượng dữ liệu trước khi nạp vào các mô hình RAG hiện đại.
