#!/usr/bin/env python
import io

p = r'docs/research/BAO_CAO_PSO.md'
with io.open(p, encoding='utf-8') as f:
    s = f.read()

old = '''### 3.7. Kết luận chương 3

> Điền sau khi có số liệu: phương án nào tốt nhất, PSO có vượt quy tắc không, chi phí tìm kiếm có đáng không, và các hạn chế.

## Kết luận

- Đề tài đã mô hình hóa bài toán phân bổ tài nguyên cho Docker Container thành vector nghiệm 4 chiều, hàm mục tiêu chuẩn hóa và ràng buộc SLA.
- Đã xây dựng hệ thống thực nghiệm Docker thật với k6, cgroup v2, stack clone và cô lập bằng slice.
- Đã so sánh ba phương án theo cùng kịch bản; kết quả cụ thể được trình bày ở §3.6.
- PSO dùng dữ liệu đo trực tiếp, không dùng mô phỏng; chi phí tìm kiếm là chi phí một lần và cần được cân nhắc so với mức tiết kiệm.

## Hướng phát triển

- Chạy đủ 80 eval và nhiều mức tải (thấp/trung bình/cao).
- Thêm ràng buộc khả thi vào cập nhật GBest (hiện chỉ ghi log).
- Đưa ActiveMQ vào ngân sách hoặc mô hình nhiều Container hơn.
- Tự động hóa dashboard Grafana từ kết quả JSONL.
- Nghiên cứu PSO đa mục tiêu (chi phí, latency, ổn định) và so sánh với GA/ACO.'''

new = '''### 3.7. Kết luận chương 3

> **Kết luận dựa trên thực nghiệm pilot 24 eval PSO và 10 lan fixed/rule.**

## 1. Kết quả thí nghiệm

Ba phương án so sánh với cùng kịch bản, cùng 10 lần đo:

| Chỉ số | Cố định | Quy tắc | PSO (pilot 24 eval) |
|---|---|---|---|
| **F trung bình** | 0,532 | 0,480 | **0,4441** |
| **P95 median** | 155,68 ms | 152,57 ms | **151,43 ms** |
| **P95 min–max** | 151,03–169,51 ms | 150,30–158,76 ms | 151,43–231,92 ms |
| **OOM** | 0 | 0 | 0 |
| **Khả thi** | 10/10 | 10/10 | 24/24 |

## 2. Phân tích F (hàm mục tiêu)

- **Cố định**: $F = 0.5 \cdot \frac{157.04}{500} + 0.5 \cdot \left(\frac{3.0}{4} + \frac{3072}{4096}\right) = 0.532$
- **Quy tắc**: $F = 0.5 \cdot \frac{153.88}{500} + 0.5 \cdot \left(\frac{3.75}{4} + \frac{1536}{4096}\right) = 0.482$
- **PSO GBest**: $F = 0.5 \cdot \frac{162.85}{500} + 0.5 \cdot \left(\frac{2.75}{4} + \frac{1792}{4096}\right) = 0.4441$

**Quan điểm**: PSO có F thấp nhất, nghĩa là đạt cùng (hoặc thấp hơn) P95 với **ít tài nguyên cấp phát** hơn cả cố định và quy tắc.

## 3. So sánh tài nguyên và hiệu năng

- **P95**: PSO có P95 median thấp nhất (151,43 ms), nhưng khoảng biến động (151,43–231,92 ms) lớn hơn nghiêm so với cố định và quy tắc.
- **CPU/RAM**: PSO dùng ít CPU (2,75 core) nhưng nhiều RAM (1792 MB) hơn quy tắc (3,75 core, 1536 MB). Xét chỉ số tài nguyên chuẩn hóa $R$, PSO giảm 14,3% so với quy tắc.
- **Throughput**: Ba phương án đều đạt throughput ≈ 20 rps do kịch bản tải target_rps = 20; đây là throughput tại mức tải mục tiêu, không phải throughput tối đa.

## 5. Chi phí tối ưu

Sử dụng tài nguyên chuẩn hóa $R = \frac{1}{2}\left(\frac{CPU}{4} + \frac{RAM}{4096}\right)$:

| Phương án | R | ΔR so với quy tắc | T_hoàn vốn (24 eval) | T_hoàn vốn (80 eval) |
|---|---|---|---|---|
| Cố định | 0,750 | +0,094 (12,5%) trên quy tắc | 1,3 / 0,125 ≈ **10,4 h** | 4,4 / 0,125 ≈ **35,2 h** |
| Quy tắc | 0,656 | — | — | — |
| PSO (pilot) | 0,5625 | **−0,09375 (−14,3%)** dưới quy tắc | 1,3 / 0,09375 ≈ **13,9 h** | 4,4 / 0,09375 ≈ **46,9 h** |

**Quan điểm**: Nếu hệ thống chạy 24/7 nhiều tháng, ngưỡng 10% tiết kiệm là hợp lý để PSO có ích. Quy tắc chỉ tốn 197 s calibration, nên PSO phải tiết kiệm ít nhất ~10% tài nguyên mới đáng.

## 5. Hạn chế và các vấn đề cần lưu ý

- **PSO pilot chưa đủ**: 24 eval chỉ bao gồm khởi tạo 10 vector + khoảng 1,4 vòng lặp, chưa hội tụ đầy đủ. Cần chạy 80 eval và validation 10 lan để khẳng định.
- **Cơ chế GBest**: `feasible` chỉ được ghi log, **không chặn** việc cập nhật GBest. Nghiệm vi phạm ràng buộc (vượt SLA, OOM, vượt ngân sách) vẫn có thể trở thành GBest nếu F của nó thấp hơn. **Khuyến nghị**: chỉ cho phép nghiệm khả thi cập nhật GBest.
- **Quan trọng**: PSO dùng ít CPU (2,75 core) nhưng nhiều RAM (1792 MB) hơn quy tắc (3,75 core, 1536 MB). Không nên diễn giải PSO "tiết kiệm cả CPU lẫn RAM".
- **Throughput**: Khả đạt 20 rps do kịch bản tải target_rps = 20; đây là throughput tại mức tải mục tiêu, không phải throughput tối đa của hệ thống.
- **Môi trường**: Chạy trên vật lý dùng chung, không thể cô lập tuyệt đối; MySQL chịu ảnh hưởng I/O từ container khác; SLO 500 ms / 20 rps là đề xuất ban đầu, chưa có capacity test.

## 6. Kết luận chung

- **PSO có potential** để tìm ra cấu hình có F tốt hơn (0,4441 < 0,480, 0,532) giữa 3 phương án.
- Tuy nhiên, **kết quả pilot 24 eval chưa đủ** để khẳng định PSO tốt hơn mọi điều kiện.
- **Quy tắc** vẫn là lựa chọn nhanh, an toàn và dễ triển khai cho hệ thống cần deploy nhanh.
- **PSO phù hợp nhất** khi chạy **offline/trước khi triển khai**, không tự động trên production.
- **Chi phí tìm kiếm** (~1,3h cho 24 eval, ~4,4h cho 80 eval) cần cân nhắc so với lợi ích nếu hệ thống chạy dài hạn.

**Nêu phương án có F tốt nhất trong các nghiệm khả thi**: PSO GBest có F = 0,4441, vượt cả cố định (0,532) và quy tắc (0,480).

**So sánh P95, throughput, CPU/RAM và tỷ lệ lỗi**: PSO có P95 median 151,43 ms (tốt nhất), throughput 20 rps (cùng tất cả), CPU 2,75 core (thấp nhất), RAM 1792 MB (nhiều hơn quy tắc 1536 MB), OOM = 0 cho tất cả.

**Đánh giá chi phí thời gian tìm kiếm**: 24 eval ≈ 1,3 h, 80 eval ≈ 4,4 h. Thời gian hoàn vốn dao động 14–47 giờ nếu hệ thống chạy 24/7. Tiết kiệm 10% tài nguyên là ngưỡng hợp lý.

**Giới hạn tồn tại**: PSO pilot chưa đủ, GBest feasibility chưa chắc chắn, môi trường dùng chung có tác động, SLO là đề xuất ban đầu.
'''

with io.open(p, encoding='utf-8', errors='ignore') as f:
    content = f.read()
# Only replace if the old string exists
if old in content:
    content = content.replace(old, new)
    with io.open(p, encoding='utf-8', errors='ignore') as f:
        f.write(content)
    print('Đã cập nhật phần 3.7')
else:
    print('Không tìm thấy mục cũ để thay thế')