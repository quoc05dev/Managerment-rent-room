TRƯỜNG ĐẠI HỌC ................................................

KHOA ........................................................

# ĐỒ ÁN TỐT NGHIỆP ĐẠI HỌC

## NGHIÊN CỨU VÀ ỨNG DỤNG THUẬT TOÁN PARTICLE SWARM OPTIMIZATION (PSO) TRONG TỐI ƯU HÓA PHÂN BỔ TÀI NGUYÊN CPU VÀ RAM CHO DOCKER CONTAINER

Sinh viên thực hiện: ................................................  
Mã sinh viên: ........................................................  
Lớp: ..................................................................  
Giảng viên hướng dẫn: .................................................

Hà Nội – 2026

---

## TÓM TẮT

Đồ án khảo sát việc sử dụng thuật toán Particle Swarm Optimization (PSO) để lựa chọn giới hạn CPU và RAM cho hai container backend và MySQL. Bài toán được đặt trong ngân sách 4 core CPU, 4096 MB RAM, với yêu cầu P95 không vượt 500 ms và không xảy ra OOM. Mỗi nghiệm được đánh giá bằng cách áp cấu hình Docker, chạy tải bằng k6 và thu thập số liệu từ cgroup v2. PSO được so sánh với cấu hình cố định và phương pháp theo quy tắc trên cùng kịch bản tải 20 request/giây.

Trong đợt thực nghiệm, PSO thực hiện 24 evaluation để tìm nghiệm; cấu hình tốt nhất sau đó được kiểm tra thêm 10 lần. F trung bình của PSO đạt 0,437, thấp hơn phương pháp theo quy tắc (0,482) và cấu hình cố định (0,532). P95 giữa ba phương án không khác biệt có ý nghĩa thống kê theo kiểm định Mann–Whitney; do đó, kết quả cho thấy PSO giảm tài nguyên chuẩn hóa ở mức độ trễ tương đương, chứ không chứng minh PSO làm ứng dụng phản hồi nhanh hơn. Mức tiết kiệm tài nguyên chuẩn hóa so với phương pháp theo quy tắc là khoảng 14,3%. Kết quả còn giới hạn bởi một máy chủ dùng chung, một mức tải và ngân sách tìm kiếm 24 evaluation.

**Từ khóa:** Docker, phân bổ tài nguyên, CPU, RAM, PSO, cgroup v2, tối ưu hóa hộp đen.

---

<!-- TOC -->

## DANH MỤC TỪ VIẾT TẮT

| Từ viết tắt | Diễn giải |
|---|---|
| CPU | Central Processing Unit – bộ xử lý trung tâm |
| RAM | Random Access Memory – bộ nhớ truy cập ngẫu nhiên |
| PSO | Particle Swarm Optimization – tối ưu hóa bầy đàn |
| SLA | Service Level Agreement – thỏa thuận mức dịch vụ |
| P95 | Phân vị thứ 95 của thời gian phản hồi |
| OOM | Out of Memory – tình trạng cạn bộ nhớ |
| cgroup | Control group – cơ chế quản lý tài nguyên tiến trình trên Linux |
| GBest/PBest | Nghiệm tốt nhất toàn đàn/cá thể |

---

# MỞ ĐẦU

## Lý do chọn đề tài

Các container trên cùng một máy chủ chia sẻ CPU và bộ nhớ. Docker cho phép đặt giới hạn cho từng container, nhưng giá trị giới hạn cần đủ để đáp ứng tải và không nên cao hơn mức cần thiết [4]. Nếu cấp thiếu CPU, request có thể phải chờ; nếu giới hạn bộ nhớ quá thấp, tiến trình có nguy cơ bị hệ điều hành dừng do OOM. Ngược lại, cấu hình dư làm giảm khả năng sử dụng hiệu quả tài nguyên máy chủ.

Vấn đề này thể hiện rõ trong hệ thống được khảo sát. Ở baseline nội bộ, cùng kịch bản 5 request/giây cho kết quả P95 tăng từ 12,89 ms khi cơ sở dữ liệu gần rỗng lên 174,76 ms sau khi nạp dữ liệu thử nghiệm. Đây là ví dụ cho thấy cấu hình dựa trên một trạng thái dữ liệu ban đầu có thể không còn phù hợp khi hệ thống thay đổi. Số liệu này lấy từ biên bản môi trường và baseline của đồ án, không phải kết quả PSO [8].

## Mục tiêu nghiên cứu

Mục tiêu của đồ án là xây dựng và đánh giá quy trình tìm giới hạn CPU/RAM cho backend và MySQL bằng PSO. Cụ thể, đồ án: (i) biểu diễn cấu hình tài nguyên thành vector nghiệm; (ii) xây dựng hàm mục tiêu có xét P95, ngân sách và vi phạm SLA; (iii) triển khai bộ đánh giá trên Docker thật; và (iv) so sánh PSO với cấu hình cố định và phân bổ theo quy tắc. Phạm vi đóng góp là mô hình hóa và thực nghiệm; đồ án không đề xuất một biến thể PSO mới.

## Đối tượng và phạm vi

Đối tượng nghiên cứu là giới hạn CPU/RAM của hai container backend Spring Boot và MySQL. ActiveMQ giữ nguyên cấu hình trong toàn bộ thí nghiệm. Thực nghiệm dùng một stack clone, dữ liệu tổng hợp và một mức tải mục tiêu 20 request/giây. Vì vậy, kết quả chỉ phản ánh ứng dụng, dữ liệu và máy chủ trong phạm vi khảo sát; không đại diện cho mọi hệ thống container.

## Phương pháp nghiên cứu

Đồ án kết hợp khảo cứu tài liệu, mô hình hóa hàm mục tiêu và thực nghiệm có kiểm soát. Với mỗi vector tài nguyên, runner cập nhật giới hạn Docker, chạy kịch bản tải bằng k6, lấy số liệu CPU/RAM từ cgroup v2 và tính giá trị F. Việc đặt giới hạn CPU/bộ nhớ dựa trên giao diện tài nguyên của Docker và cơ chế cgroup trên Linux [4], [5]. PSO và hai phương án đối chứng sử dụng cùng dữ liệu, endpoint và tải; cấu hình GBest được kiểm tra lặp lại trước khi so sánh.

## Bố cục báo cáo

Chương 1 giới thiệu bài toán và cơ sở lý thuyết. Chương 2 trình bày mô hình, hàm mục tiêu và cách triển khai PSO. Chương 3 mô tả môi trường, giao thức đo, kết quả và các giới hạn của thực nghiệm. Cuối báo cáo là kết luận, tài liệu tham khảo và phụ lục tái lập.

---

# CHƯƠNG 1. BÀI TOÁN PHÂN BỔ TÀI NGUYÊN VÀ CƠ SỞ LÝ THUYẾT

## 1.1. Bài toán phân bổ tài nguyên cho Docker Container

### 1.1.1. Container và cơ chế giới hạn tài nguyên

Container là một tiến trình hoặc nhóm tiến trình được cô lập bằng namespace và quản lý tài nguyên thông qua control group (cgroup). Trên Linux, cgroup v2 cung cấp các bộ điều khiển CPU và bộ nhớ; Docker ánh xạ giới hạn của container xuống các cơ chế này [4], [5]. Đồ án tập trung vào hai tài nguyên đó.

- **CPU quota**: Docker `--cpus=N` được ánh xạ thành băng thông CPU trong cgroup, chẳng hạn `cpu.max = 200000 100000` tương ứng giới hạn tương đương 2 core. Đây là mức trần, không phải phần CPU được dành riêng cho container; lượng CPU thực nhận còn phụ thuộc tranh chấp trên máy chủ [4], [5].
- **CPU shares/weight**: `--cpu-shares` (tương ứng `cpu.weight` trong cgroup v2) điều chỉnh tỷ trọng CPU khi có tranh chấp, không đặt trần tuyệt đối [5].
- **Giới hạn bộ nhớ**: Docker `--memory=M` đặt giới hạn bộ nhớ cho container. Khi cgroup không thể thu hồi đủ bộ nhớ ở mức giới hạn, cơ chế OOM có thể dừng tiến trình trong nhóm đó [4], [5].
- **OOM và restart**: Docker ghi nhận `OOMKilled` và `RestartCount`; cgroup ghi `memory.events` với các bộ đếm `oom`, `oom_kill`. Cần phân biệt “sự kiện OOM” với “tiến trình bị kill”.

### 1.1.2. Ảnh hưởng đến hiệu năng

Với một ứng dụng web, các chỉ số quan trọng là:

- **Thời gian phản hồi trung bình** và **P95**: P95 là ngưỡng mà 95% request có thời gian phản hồi nhỏ hơn hoặc bằng; P95 nhạy với đuôi chậm hơn giá trị trung bình.
- **Throughput**: số request xử lý được mỗi giây.
- **Tỉ lệ lỗi**: request thất bại hoặc vượt ngưỡng SLA.
- **Mức sử dụng CPU/RAM thực tế** so với giới hạn được cấp.

Thiếu CPU làm request phải xếp hàng, P95 tăng. Thiếu RAM gây GC liên tục hoặc OOM. Dư CPU/RAM làm tăng chi phí và giảm số Container có thể chạy trên cùng máy chủ. Bài toán đặt ra là chọn giới hạn **đủ dùng nhưng không dư**, trong một ngân sách chung.

### 1.1.3. Phát biểu bài toán

Cho một nhóm gồm \(N\) Container (trong đề tài là backend và MySQL; ActiveMQ được cố định), cần chọn vector:

X = [CPU_1, RAM_1, \ldots, CPU_N, RAM_N]

sao cho:

1. Tổng CPU cấp phát không vượt ngân sách \(CPU_{avail}\).
2. Tổng RAM cấp phát không vượt ngân sách \(RAM_{avail}\).
3. Ứng dụng đạt chất lượng dịch vụ: P95 không vượt \(L_{SLA}\), không có OOM, tỉ lệ lỗi trong ngưỡng cho phép.
4. Chi phí tài nguyên (CPU + RAM) càng nhỏ càng tốt.

Đây là bài toán tối ưu có ràng buộc, hàm mục tiêu phụ thuộc vào kết quả đo thực nghiệm nên không có công thức giải tích; mỗi lần đánh giá một nghiệm cần triển khai cấu hình và chạy tải thật.

## 1.2. Hạn chế của phương pháp cấu hình tài nguyên cố định

Cấu hình cố định giữ nguyên một mức CPU/RAM sau khi thiết lập. Cách này dễ vận hành, nhưng không phản ánh thay đổi của tải và dữ liệu. Trong hệ thống được nghiên cứu, stack production có 7 container và **chưa đặt `cpus` hoặc `mem_limit` cho container nào** [8]. Vì vậy, hệ thống chưa có giới hạn tài nguyên ở cấp container. Từ hiện trạng này phát sinh một số vấn đề:

- **Không có trần ở cấp container**: container có thể sử dụng phần tài nguyên sẵn có của máy chủ, gây ảnh hưởng đến workload khác khi có tranh chấp.
- **Không có cơ sở định lượng**: không biết cấu hình nào là đủ; khi cần đặt trần thì phải ước lượng.
- **Không thích ứng với tải**: cùng một cấu hình được dùng cho tải thấp và tải cao. Tải thấp gây lãng phí; tải cao gây trễ hoặc OOM.
- **Khó tái lập và so sánh**: không có quy trình đo để biết cấu hình mới tốt hơn hay xấu hơn.

Số liệu baseline của đồ án minh họa ảnh hưởng của trạng thái dữ liệu: ở cùng mức tải 5 request/giây, P95 là **12,89 ms** khi database gần rỗng và **174,76 ms** sau khi nạp 5.000 phòng cùng dữ liệu liên quan. Chênh lệch khoảng 13,6 lần. Đây chưa phải phép đo so sánh cấu hình tài nguyên; nó cho thấy lý do cần kiểm tra cấu hình trong điều kiện dữ liệu đại diện hơn.

Với cấu hình cố định, người vận hành vẫn phải quyết định nên giảm CPU hay RAM và giảm đến mức nào để P95 còn đạt yêu cầu. Đây là quyết định cần được kiểm tra bằng số liệu, thay vì chỉ dựa vào một ước lượng ban đầu.

## 1.3. Các hướng tiếp cận phân bổ tài nguyên

| Hướng | Cách làm | Ưu điểm | Nhược điểm |
|---|---|---|---|
| Cố định | Đặt `--cpus`, `--memory` một lần | Đơn giản, dễ vận hành | Không thích ứng tải; dư hoặc thiếu |
| Theo quy tắc | Đo mức dùng, nhân hệ số an toàn, làm tròn | Có cơ sở đo; rẻ; dễ giải thích | Quy tắc và hệ số vẫn do người chọn; không tối ưu toàn cục |
| Tối ưu hóa | Tìm kiếm nghiệm theo hàm mục tiêu | Khám phá nhiều tổ hợp; có thể tìm tốt hơn | Tốn thời gian đo; cần kiểm soát nhiễu |

Đồ án chọn PSO để khảo sát vì:

- Các biến CPU và RAM tạo thành không gian tìm kiếm nhiều chiều với bước rời rạc.
- Hàm mục tiêu được tính từ phép đo tải, nên không có đạo hàm khả dụng để dùng trực tiếp.
- PSO chỉ cần giá trị hàm mục tiêu tại các nghiệm đã đo; cách tiếp cận này được giới thiệu trong công trình gốc của Kennedy và Eberhart [1].
- Miền nghiệm và ngân sách có thể được xử lý bằng cơ chế sửa nghiệm, còn điều kiện SLA được kiểm tra riêng trước khi cập nhật nghiệm tốt nhất.

Các đặc điểm trên khiến PSO trở thành một lựa chọn có thể thử nghiệm, nhưng chưa đủ để khẳng định thuật toán sẽ luôn tốt hơn quy tắc hoặc tìm được tối ưu toàn cục. Chi phí đo từng nghiệm và nhiễu của máy chủ cần được tính đến khi diễn giải kết quả [2].

## 1.4. Cơ sở lý thuyết về Particle Swarm Optimization

PSO được Kennedy và Eberhart công bố năm 1995 như một phương pháp tối ưu dựa trên quần thể [1]. Mỗi cá thể (particle) lưu vị trí hiện tại và thông tin về nghiệm tốt nhất mà cá thể đó từng tìm được. Trong dạng PSO toàn cục được dùng ở đồ án, các thành phần chính gồm:

- **Vị trí** \(x_i\): một nghiệm trong không gian tìm kiếm.
- **Vận tốc** \(v_i\): hướng và độ lớn di chuyển.
- **PBest** \(p_i\): nghiệm tốt nhất cá thể từng đạt.
- **GBest** \(g\): nghiệm tốt nhất toàn quần thể.

Cập nhật vận tốc và vị trí:

\[
v_i^{d}(t+1) = w \cdot v_i^{d}(t)
+ c_1 r_1 \left(p_i^{d} - x_i^{d}(t)\right)
+ c_2 r_2 \left(g^{d} - x_i^{d}(t)\right)
\]

\[
x_i^{d}(t+1) = x_i^{d}(t) + v_i^{d}(t+1)
\]

Trong đó, \(w\) điều chỉnh mức giữ lại vận tốc trước đó; \(c_1\) và \(c_2\) lần lượt điều chỉnh ảnh hưởng của PBest và GBest; còn \(r_1, r_2\) là các giá trị ngẫu nhiên trong \([0,1]\). Việc giới hạn vận tốc và sửa vị trí là các lựa chọn triển khai để kiểm soát bước tìm kiếm. Phân tích động lực và điều kiện hội tụ của các biến thể PSO đã được trình bày trong [2]; đồ án không xem các tham số đang dùng là tối ưu cho mọi bài toán.

Trong bài toán này, mỗi lần đánh giá cần áp cấu hình và chạy tải thật, do đó chi phí đo là một phần đáng kể của quá trình tìm kiếm. PSO không cần thông tin đạo hàm, nhưng không bảo đảm tìm được tối ưu toàn cục; số evaluation và điều kiện dừng vì thế cần được báo cáo cùng với nghiệm tìm được [1], [2].

## 1.5. Nghiên cứu liên quan và định hướng đề tài

Chen và Xiao đề xuất một biến thể PSO đa mục tiêu, song song cho bài toán lập lịch microservice trong môi trường container [3]. Công trình đó hướng tới phân lịch trên cụm và cân bằng nhiều mục tiêu. Đồ án này có phạm vi hẹp hơn: lựa chọn giới hạn CPU/RAM cho hai container trên một máy chủ, với hàm mục tiêu được tính từ P95 và ngân sách tài nguyên. Vì vậy, kết quả của hai bài toán không được so sánh trực tiếp như cùng một benchmark.

Từ phạm vi trên, đóng góp của đồ án gồm:

1. Biểu diễn giới hạn CPU/RAM của backend và MySQL bằng vector nghiệm bốn chiều.
2. Xây dựng hàm mục tiêu kết hợp P95, mức tài nguyên cấp phát và mức phạt SLA/OOM.
3. Triển khai bộ đánh giá trên Docker thật và so sánh ba phương án trong cùng giao thức tải.
4. Đánh giá mức tiết kiệm tài nguyên cùng chi phí thời gian tìm kiếm.

## 1.6. Kết luận chương 1

Chương 1 đã xác định bài toán là lựa chọn giới hạn tài nguyên trong điều kiện ngân sách và SLA. Cấu hình cố định dễ vận hành nhưng không giải quyết được việc cân đối giữa nhiều container; phương pháp theo quy tắc bổ sung dữ liệu đo nhưng vẫn phụ thuộc hệ số do người thiết kế đặt ra. PSO được đưa vào nghiên cứu như một phương án tìm kiếm không cần đạo hàm. Chương 2 cụ thể hóa cách biểu diễn nghiệm và cách đánh giá từng cấu hình.

---

# CHƯƠNG 2. XÂY DỰNG MÔ HÌNH VÀ THUẬT TOÁN PSO TỐI ƯU PHÂN BỔ CPU/RAM

## 2.1. Nguyên lý và mô hình toán học của PSO

### 2.1.1. Biểu diễn quần thể

Với \(N\) Container cần tối ưu, mỗi cá thể \(i\) là một vector:

\[
X_i = [CPU_{i,1}, RAM_{i,1}, CPU_{i,2}, RAM_{i,2}, \ldots, CPU_{i,N}, RAM_{i,N}]
\]

Trong đề tài, \(N=2\) (backend và MySQL), nên:

\[
X_i = [CPU_{be}, RAM_{be}, CPU_{db}, RAM_{db}]
\]

Mỗi chiều là một biến quyết định. ActiveMQ được cố định ở 0,5 core / 512 MB và không đưa vào vector vì tải của nó không phải biến cần tối ưu trong phạm vi đề tài; đây là giả định cần nêu rõ.

### 2.1.2. Miền giá trị và đơn vị

| Biến | Đơn vị | Min | Max | Bước |
|---|---|---|---|---|
| CPU backend | core | 0,50 | 4,00 | 0,25 |
| RAM backend | MB | 768 | 4096 | 128 |
| CPU MySQL | core | 0,50 | 4,00 | 0,25 |
| RAM MySQL | MB | 768 | 4096 | 128 |

Bước 0,25 core và 128 MB tương ứng với đơn vị Docker chấp nhận và đủ mịn để quan sát đánh đổi. Sau mỗi bước cập nhật, nghiệm được làm tròn **xuống** theo bước (floor-snap) để không vượt ngân sách.

### 2.1.3. Tham số PSO

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| Số cá thể (swarm) | 10 | Cân bằng giữa đa dạng và chi phí |
| Số vòng lặp | 8 | Đủ cho không gian 4 chiều nhỏ |
| \(w\) | 0,72 | Quán tính |
| \(c_1, c_2\) | 1,49 | Học từ PBest và GBest |
| \(v_{max}\) | 20% miền | Chặn bước nhảy |
| Seed | 42 | Tái lập |
| Điều kiện dừng | 8 vòng hoặc 80 eval hoặc 3 vòng không cải thiện | Tránh tốn thời gian |

## 2.2. Mô hình hóa bài toán phân bổ CPU/RAM

### 2.2.1. Hàm mục tiêu

Hàm mục tiêu xếp hạng cấu hình theo ba yếu tố: độ trễ, tài nguyên cấp phát và vi phạm SLA. Đồ án sử dụng biểu thức:

F = α · L_norm + β · R_norm + γ · P_SLA

với:

L_norm = P95 / L_SLA

R_norm = 1/2 ( (sum CPU_j)/CPU_avail + (sum RAM_j)/RAM_avail )

P_SLA = max(0, (P95 - L_SLA)/L_SLA) + λ_oom * n_OOM

Trong đó:

- \(P95\) là thời gian phản hồi phân vị 95, đo bằng k6.
- \(L_{SLA} = 500\) ms là ngưỡng SLA tạm thời.
- \(CPU_{avail} = 4\) core, \(RAM_{avail} = 4096\) MB là ngân sách.
- \(\alpha = 0,5\), \(\beta = 0,5\), \(\gamma = 1,0\).
- \(λ_{oom} = 100\) để một lần OOM chi phối mạnh hơn mọi khác biệt nhỏ về tài nguyên.
- \(n_{OOM}\) là số sự kiện OOM trong lần đo.

**Chuẩn hóa các thành phần.** P95, CPU và RAM có đơn vị khác nhau. Chia cho giới hạn tương ứng đưa chúng về đại lượng không thứ nguyên: \(L_{norm}=1\) khi P95 chạm ngưỡng SLA, còn \(R_{norm}=1\) khi tổng tài nguyên sử dụng hết ngân sách.

**Trọng số.** Đồ án đặt \(\alpha=\beta=0,5\) để cho thành phần độ trễ và tài nguyên trọng số bằng nhau; \(\gamma=1\) áp dụng cho phần phạt SLA. Đây là lựa chọn thiết kế cho thực nghiệm, không phải giá trị tối ưu phổ quát. Ảnh hưởng của từng thành phần được minh họa trong phân tích kết quả.

**Vai trò của \(P_{SLA}\).** Nếu chỉ cộng độ trễ chuẩn hóa và chi phí, cấu hình rất tiết kiệm nhưng vượt SLA vẫn có thể nhận điểm thấp. Thành phần phạt làm tăng F khi P95 vượt ngưỡng hoặc có OOM. Trong mã nguồn, điều kiện khả thi còn được kiểm tra riêng trước khi cập nhật GBest; vì vậy, nghiệm vi phạm SLA, ngân sách hoặc điều kiện ổn định không được chọn làm kết quả cuối.

**Cơ chế ràng buộc trong mã hiện tại:** `feasible` (P95 ≤ SLA, không OOM, không restart, lỗi ≤ 1%) **và** tổng CPU/RAM trong ngân sách là điều kiện bắt buộc để cập nhật GBest. Hàm `is_feasible(metrics, vec, cfg)` kiểm tra cả SLA lẫn ngân sách; GBest chỉ cập nhật khi `feasible=True` (`if feas and f < gbest_f`), ở cả bước khởi tạo lẫn vòng lặp, nên nghiệm vượt SLA/OOM/vượt ngân sách không thể thành GBest.

**Phân biệt PBest và GBest.** Trong triển khai, PBest cập nhật theo F nhỏ nhất của từng cá thể, còn GBest chỉ nhận nghiệm khả thi. Cách làm này giữ lại lịch sử tìm kiếm của mỗi hạt nhưng vẫn bảo đảm nghiệm xuất cuối cùng thỏa điều kiện ràng buộc. Mức phạt OOM \(λ_{oom}=100\) bổ sung tín hiệu cho hàm mục tiêu; nó không thay thế bước kiểm tra khả thi.

**Ví dụ tính F bằng số liệu thật.** Với cấu hình cố định backend 2,0 core / 2048 MB và MySQL 1,0 core / 1024 MB, P95 trung bình 10 lần đo là 157,04 ms, không OOM:

- \(L_{norm} = 157{,}04 / 500 = 0{,}3141\).
- Tổng CPU = 3,0 core, tổng RAM = 3072 MB.
- R_norm = 1/2 (3.0/4 + 3072/4096) = 1/2 (0.75 + 0.75) = 0.75
- P_SLA = 0.
- F = 0,5 × 0,3141 + 0,5 × 0,75 = 0,1570 + 0,3750 = 0,532

Với nghiệm PSO GBest (backend 1,50 core / 768 MB; MySQL 1,25 core / 1024 MB), lần đo GBest cho P95 = 162,85 ms:

- L_norm = 162,85 / 500 = 0,3257
- Tổng CPU = 2,75 core, tổng RAM = 1792 MB.
- R_norm = 1/2 (2,75/4 + 1792/4096) = 1/2 (0,6875 + 0,4375) = 0,5625
- P_SLA = 0 (P95 = 162,85 ms < 500 ms).
- F = 0,5 × 0,3257 + 0,5 × 0,5625 = 0,16285 + 0,28125 = **0,4441**

Hai phép tính cho thấy F phản ánh cả độ trễ lẫn mức cấp phát. Tuy vậy, một lần đo GBest không đủ để đại diện cho độ ổn định của cấu hình. Vì thế, phần so sánh chính sử dụng trung bình của 10 lần validation; cấu hình theo quy tắc cũng được giữ làm baseline, thay vì chỉ so với cấu hình cố định.

Để tránh nhầm giữa phép đo GBest đơn lẻ và kết quả validation, các giá trị trung bình dùng cho so sánh được tính riêng như sau:
- **Cố định**: F = 0,5 × (157,04/500) + 0,25 × (3,0/4 + 3072/4096) ≈ **0,532**.
- **Quy tắc**: F = 0,5 × (153,88/500) + 0,25 × (3,75/4 + 1536/4096) ≈ **0,482**.
- **PSO GBest** (trung bình 10 lần validate, P95=156,03): F = 0,5 × (156,03/500) + 0,25 × (2,75/4 + 1792/4096) ≈ **0,437** (lần đo GBest đơn lẻ: 0,4441).

P95 của ba phương án nằm trong các khoảng chồng lấn. Do đó, F thấp hơn cần được diễn giải chủ yếu theo mức tài nguyên cấp phát; kết luận về khác biệt độ trễ chỉ được đưa ra sau kiểm định thống kê ở Chương 3.

### 2.2.2. Ràng buộc

sum_j CPU_j ≤ CPU_avail = 4.0

sum_j RAM_j ≤ RAM_avail = 4096 MB

CPU_j ∈ [0.5; 4.0], RAM_j ∈ [768; 4096]

P95 ≤ 500 ms, n_OOM = 0, error_rate ≤ 1%

Ngoài ra, giá trị sau khi làm tròn phải là giá trị Docker chấp nhận (bội số 0,25 core; MB nguyên).

**Cơ chế sửa nghiệm (`repair`)**: sau khi PSO cập nhật vị trí, nghiệm được xử lý theo thứ tự:

1. Clamp từng biến vào miền.
2. Nếu tổng vượt ngân sách, scale toàn bộ theo tỉ lệ.
3. Floor-snap theo bước 0,25 core / 128 MB.
4. Nếu vẫn vượt, giảm dần Container có giá trị lớn nhất.

Vì floor-snap, giá trị thực luôn **nhỏ hơn hoặc bằng** giá trị PSO đề xuất. Điều này an toàn về ngân sách nhưng có thể làm mất phần lẻ có lợi.

**Phạm vi ngân sách.** Ngân sách 4 core/4096 MB áp dụng cho backend và MySQL; ActiveMQ được giữ cố định ở 0,5 core/512 MB. Slice thực nghiệm đặt `CPUQuota=500%` và `MemoryMax=6G` để mức giới hạn bên ngoài không cắt các nghiệm gần trần ngân sách.

### 2.2.3. Dữ liệu dùng để đánh giá nghiệm

Trong đồ án, giá trị hàm mục tiêu không được dự đoán từ dữ liệu lịch sử. Mỗi nghiệm được áp vào stack clone và đo theo cùng kịch bản tải.

Với mỗi nghiệm \(X_i\):

1. **Áp cấu hình**: `docker update --cpus=... --memory=...` cho backend và MySQL; sau đó restart backend để JVM đọc lại `MaxRAMPercentage` (heap = 70% giới hạn).
2. **Chờ healthy**: gọi `/health` đến khi 200; nếu backend OOM hoặc không lên, nghiệm bị coi là không khả thi.
3. **Chạy tải**: k6 chạy 60 s warmup và 120 s steady ở mức 20 request/giây, luân phiên ba endpoint: `/health`, `/room/rent-home` và `/room/1000001/rentaler`. Bộ phát tải dùng mô hình arrival-rate để giữ tốc độ khởi tạo iteration độc lập với thời gian phản hồi của hệ thống [7].
4. **Lấy chỉ số**:
   - P95, error rate, số request: từ k6 (`steady.json`).
   - CPU dùng và CPU đỉnh: từ `cpu.stat` (`usage_usec`) đọc mỗi 1 s.
   - RAM đỉnh: từ `memory.current` đọc mỗi 1 s.
   - OOM, OOM kill, restart: từ `memory.events` và `docker inspect`.
   - Throttle: từ `cpu.stat` (`throttled_usec`).
5. **Tính F** theo công thức trên.

Như vậy, mỗi giá trị F trong vòng tìm kiếm được tính từ số liệu của một cấu hình chạy thật. Cách đánh giá này phản ánh hệ thống đang khảo sát, nhưng tốn khoảng ba phút cho mỗi nghiệm và chịu ảnh hưởng của tải nền trên máy chủ.

### 2.2.4. Quy trình 6 bước

1. **Khởi tạo**: sinh 10 vector ngẫu nhiên trong miền, sửa nghiệm cho hợp lệ.
2. **Đánh giá**: với mỗi vector, áp cấu hình, chạy tải, thu chỉ số, tính \(F\).
3. **Cập nhật nghiệm tốt nhất**: cập nhật PBest theo F; chỉ cập nhật GBest nếu nghiệm khả thi và có F thấp hơn GBest hiện tại.
4. **Di chuyển**: cập nhật vận tốc và vị trí theo công thức PSO.
5. **Sửa nghiệm**: clamp, scale, floor-snap, trừ dần nếu vượt ngân sách.
6. **Dừng**: đủ số vòng/eval, hoặc GBest không cải thiện 3 vòng; xuất GBest và log.

Quy trình tìm kiếm được tóm tắt trong Hình 2.1. Mã giả dưới đây thể hiện các bước chính; điều kiện khả thi được áp dụng khi cập nhật GBest.

![Sơ đồ vòng lặp PSO](../QuyTrinhPSO.png)

Hình 2.1. Quy trình đánh giá và cập nhật nghiệm trong PSO.

Mã giả:

```
khởi tạo swarm, velocity, pBest, gBest
for t in 0..iterations-1:
    for mỗi particle i:
        nếu t > 0: cập nhật velocity, position, repair
        metrics = evaluate(particle_i)      # chạy Docker + k6 thật
        f = fitness(particle_i, metrics)
         cập nhật pBest_i; cập nhật gBest nếu feasible
        ghi log
    nếu gBest không cải thiện 3 vòng: dừng
xuất gBest, tổng thời gian, số eval
```

## 2.3. Phân tích chi phí và thiết kế

### 2.3.1. Chi phí đánh giá

Mỗi eval gồm: restart backend (~10–30 s), warmup 60 s, steady 120 s, thu thập và tính toán. Thực đo được khoảng **195–201 s/eval** (khoảng 3,3 phút). Với 80 eval, tổng thời gian tìm kiếm xấp xỉ **4,4 giờ**; đây là chi phí một lần, không phải chi phí theo request. Với 24 eval (pilot), khoảng **1,3 giờ**.

Chi phí này phải được so sánh với lợi ích tài nguyên tiết kiệm được. Nếu PSO chỉ tiết kiệm 0,1 core nhưng mất 4,4 giờ tìm kiếm, lợi ích có thể không đáng; nếu tiết kiệm 1 core + 1 GB và hệ thống chạy dài ngày, chi phí được hoàn lại. Chương 3 đưa ra công thức và số liệu cụ thể.

### 2.3.2. Vì sao không chạy song song các eval?

Chạy song song nhiều cấu hình trên cùng máy chủ sẽ khiến các cấu hình tranh chấp CPU/RAM/đĩa, làm sai kết quả. Vì vậy các eval được chạy tuần tự. Đây là lý do chi phí tìm kiếm tuyến tính theo số eval.

### 2.3.3. Giả định và rủi ro

- Máy chủ dùng chung với nhiều Container khác; tải nền thay đổi giữa các eval.
- Không cô lập đĩa và mạng; MySQL dùng chung đĩa với các Container khác.
- Chỉ restart backend, không restart MySQL; buffer pool ấm dần giữa các eval.
- Mỗi cấu hình chỉ chạy 1 lần trong vòng lặp; nhiễu đo có thể lớn hơn khác biệt giữa các nghiệm.
- SLO 500 ms và 20 rps là tạm thời; nếu quá lỏng, mọi cấu hình đều đạt và PSO chỉ tối thiểu hóa tài nguyên; nếu quá chặt, mọi cấu hình đều trượt.

## 2.4. Kết luận chương 2

Chương 2 đã xác định vector nghiệm, miền tìm kiếm, ngân sách và hàm mục tiêu; đồng thời mô tả cách sửa nghiệm và điều kiện khả thi của GBest. Sang Chương 3, mô hình này được áp dụng trên stack clone để so sánh ba phương án bằng số liệu đo.

---

# CHƯƠNG 3. TRIỂN KHAI HỆ THỐNG VÀ THỰC NGHIỆM ĐÁNH GIÁ

## 3.1. Môi trường và công cụ thực nghiệm

### 3.1.1. Máy chủ

| Thành phần | Thông số |
|---|---|
| Máy chủ | VPS dùng trong thí nghiệm |
| CPU | 16 vCPU Intel Xeon Platinum 8180 @ 2,50 GHz |
| RAM | 64.301 MB |
| Swap | 0 |
| Đĩa | `/dev/sda1` 290 GB, còn ~166 GB |
| OS | Ubuntu, systemd 255 |
| Docker | 29.9.3, Compose v5.7.0, overlayfs |
| cgroup | v2, driver systemd |
| Java | Temurin 11.0.33 |
| MySQL | 8.0.46 |
| nginx | 1.24.0 (host) |

Máy chủ được dùng chung với các workload ngoài phạm vi đồ án. Tại thời điểm ghi nhận baseline, có 51 trong tổng số 64 container đang chạy; tải nền thay đổi trong các lần đo, với `load1` ghi nhận từ 1,43 đến 6,23. Đây là một nguồn nhiễu quan trọng, vì vậy chỉ số tải nền được lưu cùng từng evaluation.

### 3.1.2. Stack thực nghiệm

Để không ảnh hưởng production, một stack clone được dựng riêng:

| Service | Container | Cổng | Ghi chú |
|---|---|---|---|
| Backend | `rental-exp-backend` | `127.0.0.1:18085 → 8080` | Spring Boot, Java 11 |
| MySQL | `rental-exp-mysql` | `127.0.0.1:3317 → 3306` | DB tên `rental_home` |
| ActiveMQ | `rental-exp-activemq` | không publish | Cố định 0,5c/512MB |

Stack clone dùng MySQL riêng. Một số native query trong ứng dụng tham chiếu trực tiếp schema `rental_home`, do đó cơ sở dữ liệu thử nghiệm phải giữ tên schema này.

Dữ liệu thực nghiệm: 5.000 phòng, 221 user, 10.000 `room_media`, 10.000 `asset`, 5.000 rate/comment, 1.000 contract/maintenance/request. Đây là dữ liệu tổng hợp, không phải dữ liệu người dùng thật.

### 3.1.3. Cô lập

Stack thực nghiệm được cô lập theo các lớp sau:

- Compose project riêng `rental-exp`, tách volume và network khỏi stack production.
- cgroup v2 slice `rental-exp.slice` với `CPUQuota=500%`, `MemoryMax=6G`, `Delegate=yes`.
- Container backend/MySQL/ActiveMQ có `cgroup_parent=rental-exp.slice`.
- k6 và PSO runner chạy ngoài slice để tải đo và tiến trình điều khiển không bị tính vào ngân sách tài nguyên của các container được tối ưu.

Cgroup path thực tế do systemd lồng nhau: `/sys/fs/cgroup/rental.slice/rental-exp.slice`. Runner phải resolve path động theo container id, không hard-code `system.slice`.

### 3.1.4. Công cụ đo

- **k6** (`grafana/k6:latest`): tạo tải, xuất P95, error rate, số request.
- **cgroup v2**: đọc `cpu.stat`, `memory.current`, `memory.events` mỗi 1 s.
- **Docker inspect**: `RestartCount`, `OOMKilled`, `HostConfig.CgroupParent`.
- **Prometheus + Grafana**: giám sát host/backend (không dùng làm nguồn số liệu chính cho PSO).
- **Python 3.12 + PyYAML**: runner PSO.

## 3.2. Thiết kế hệ thống thực nghiệm

### 3.2.1. Kiến trúc

```
Internet → Cloudflare → host nginx → frontend → backend → MySQL/ActiveMQ   (production)
                                              ↘ Prometheus → Grafana

k6 (host network) → rental-exp-backend:18085 → rental-exp-mysql:3306
                         ↑
                  PSO runner (docker update, restart, đọc cgroup)
```

Quy trình từ bước chuẩn bị đến thu thập kết quả được trình bày ở Hình 3.1.

![Quy trình thực nghiệm PSO](../QuyTrinhThucNghiem.png)

Hình 3.1. Các bước chuẩn bị, chạy và tổng hợp kết quả thực nghiệm.

### 3.2.2. Kịch bản tải

- 20 request/giây (target_rps = 20).
- Warmup 60 s, steady 120 s; tổng 180 s.
- 3 endpoint: `/health`, `/room/rent-home`, `/room/1000001/rentaler?pageNo=0&pageSize=10`.
- Số request steady: 20 × 120 = 2.400.
- Throughput tính bằng `requests / steady_seconds`.

Endpoint `/room/rent-home` truy vấn tối đa 100 phòng và phát sinh nhiều truy vấn liên quan (hiện tượng N+1). Đây là đặc điểm chung của ứng dụng trong phép đo; đồ án không thay đổi mã nguồn endpoint, nên kết quả phản ánh cả ảnh hưởng của nó.

### 3.2.3. Cách áp cấu hình

Cấu hình được áp **giữa các lần chạy**, không thay đổi khi đang chạy:

1. `docker update --cpus --memory` cho backend/MySQL.
2. `docker restart rental-exp-backend` để JVM đọc lại `MaxRAMPercentage=70`.
3. Chờ `/health` 200.
4. Chạy k6.
5. Đọc chỉ số, tính F.

Backend được khởi động lại giữa các evaluation, nên mỗi lần đo có thể chịu ảnh hưởng cold start. Warmup 60 giây được dùng để giảm tác động ban đầu của JIT và cache. MySQL không được khởi động lại, vì vậy buffer pool có thể ấm dần theo thứ tự chạy; hạn chế này được tính đến khi thảo luận kết quả.

## 3.3. Ba phương án so sánh

### 3.3.1. Phân bổ cố định

| Container | CPU | RAM |
|---|---|---|
| backend | 2,00 core | 2048 MB |
| MySQL | 1,00 core | 1024 MB |
| **Tổng** | **3,00 core** | **3072 MB** |

Đây là cấu hình đại diện cho cách làm “ước lượng ban đầu”: dư CPU so với mức dùng thực (~0,78 core backend, ~0,48 core MySQL), nhưng không có cơ sở đo.

### 3.3.2. Phân bổ theo quy tắc

Quy tắc:

\[
CPU = ceil(peak_CPU × 1,5 / 0,25) × 0,25
\]

\[
RAM = ceil(peak_WS × 1,3 / 128) × 128
\]

Trong đó `peak_CPU` là CPU đỉnh lấy mẫu mỗi giây, còn `peak_WS` là bộ nhớ đỉnh. Phương án quy tắc thực hiện một lần hiệu chuẩn bằng vector cố định, sau đó giữ vector suy ra trong các lần đo còn lại. Hệ số headroom 1,5 cho CPU và 1,3 cho RAM được lựa chọn trong cấu hình thực nghiệm, không phải hằng số áp dụng cho mọi hệ thống.

### 3.3.3. Phân bổ bằng PSO

- Không gian: CPU [0,5; 4,0] bước 0,25; RAM [768; 4096] bước 128.
- Swarm 10, iterations 8, max eval 80 (pilot: 24).
- \(w=0,72\), \(c_1=c_2=1,49\), \(v_{max}=20\%\) miền, seed 42.
- Hàm mục tiêu và ràng buộc như Chương 2.
- Kết quả: vector GBest, F, số eval, thời gian tìm kiếm.

## 3.4. Kịch bản thực nghiệm

- Cùng ứng dụng, dữ liệu, máy chủ và kịch bản tải được sử dụng cho ba phương án.
- Mỗi phương án lặp 10 lần (pilot) để có phân bố, không chỉ một điểm.
- Thứ tự chạy: fixed → rule → PSO; ghi `load1` đầu/cuối mỗi eval.
- Không chạy đồng thời các phương án.
- Ghi lại mọi tham số trong `experiments/config.yaml` (version 3) và commit hash.

Phạm vi đo hiện tại chỉ gồm **một mức tải** là 20 rps. Các mức tải thấp và cao chưa được chạy, do đó chưa thể đánh giá khả năng duy trì kết quả khi cường độ tải thay đổi.

## 3.5. Chỉ số thu thập

| Chỉ số | Nguồn | Ý nghĩa |
|---|---|---|
| P95 | k6 | Độ trễ đuôi |
| P95 mean/median/min/max | tổng hợp 10 lần | Độ ổn định |
| Throughput | k6 | Năng lực xử lý |
| CPU dùng/đỉnh | cgroup `cpu.stat` | Mức tiêu thụ thực |
| RAM đỉnh | cgroup `memory.current` | Mức tiêu thụ thực |
| OOM/OOM kill/restart | `memory.events`, Docker | Độ ổn định |
| Throttle | `cpu.stat` | Mức bị bóp CPU |
| F | tính toán | Mục tiêu tổng hợp |
| Thời gian tìm kiếm | runner | Chi phí tối ưu |
| `load1` | `/proc/loadavg` | Nhiễu nền |

## 3.6. Kết quả, so sánh và thảo luận

> Số liệu dưới đây lấy từ dữ liệu chạy thật (`dry_run=false`) trong `REAL-summaries.json` và `REAL-per-run.csv`. Cấu hình GBest đã được chạy lại 10 lần độc lập (validate) trước khi so sánh; dòng PSO dùng phiên validate 10 lần, không dùng các eval lẻ của vòng tìm kiếm.

### 3.6.1. Tài nguyên cấp phát

| Phương án | CPU backend | RAM backend | CPU MySQL | RAM MySQL | Tổng CPU | Tổng RAM |
|---|---|---|---|---|---|---|
| Cố định | 2,00 | 2048 | 1,00 | 1024 | 3,00 | 3072 |
| Theo quy tắc | 2,50 | 768 | 1,25 | 768 | 3,75 | 1536 |
| PSO (GBest) | 1,50 | 768 | 1,25 | 1024 | 2,75 | 1792 |

### 3.6.2. Hiệu năng và tài nguyên thực tế

| Phương án | P95 mean (ms) | P95 median | P95 min–max | Throughput (rps) | CPU dùng (be/db) | RAM đỉnh (be/db) | OOM | Khả thi | F mean |
|---|---|---|---|---|---|---|---|---|---|
| Cố định | 157,04 | 155,68 | 151,03–169,51 | 20,01 | 0,79 / 0,49 | 647,8 / 411,3 | 0 | 10/10 | 0,532 |
| Theo quy tắc | 153,88 | 152,57 | 150,30–158,76 | 20,01 | 0,75 / 0,48 | 313,5 / 420,4 | 0 | 10/10 | 0,482 |
| PSO (validate 10 lần) | 156,03 | 156,06 | 149,61–162,36 | 20,01 | 0,82 / 0,49 | 416,9 / 433,8 | 0 | 10/10 | 0,437 |

### 3.6.3. Chi phí tìm kiếm

| Phương án | Eval tìm kiếm | Thời gian tìm kiếm | Lần đo đánh giá | Tổng thời gian đo | Thời gian/lần |
|---|---|---|---|---|---|
| Cố định | 0 | 0 | 10 | 1.971,4 s (32,9 phút) | 197,1 s |
| Theo quy tắc | 1 (calibration) | 197,2 s (3,3 phút) | 10 | 1.950,4 s (32,5 phút) | 195,0 s |
| PSO | 24 (pilot) | ~1,35 h | 10 (validate) | ~1,9 h (tìm + validate) | ~202 s |

### 3.6.4. Phân tích

#### 3.6.4.1. Cố định so với theo quy tắc

Hai phương án dùng cùng kịch bản, cùng 10 lần đo. Kết quả:

| Chỉ số | Cố định | Theo quy tắc | Thay đổi |
|---|---|---|---|
| P95 trung bình | 157,04 ms | 153,88 ms | −3,16 ms (−2,0%) |
| P95 median | 155,68 ms | 152,57 ms | −3,11 ms |
| RAM cấp phát | 3.072 MB | 1.536 MB | **−1.536 MB (−50%)** |
| RAM đỉnh backend | 647,8 MB | 313,5 MB | **−334,3 MB (−51,6%)** |
| CPU cấp phát | 3,00 core | 3,75 core | +0,75 core (+25%) |
| CPU dùng backend | 0,79 core | 0,75 core | −0,04 core |
| F trung bình | 0,532 | 0,482 | **−0,050 (−9,4%)** |
| OOM | 0 | 0 | — |

Phân rã F:

- Cố định: \(L_{norm}=157,04/500=0,3141\); \(R_{norm}=0,5(3,00/4+3.072/4.096)=0,7500\); \(F=0,1570+0,3750=0,5320\).
- Quy tắc: \(L_{norm}=153,88/500=0,3078\); \(R_{norm}=0,5(3,75/4+1.536/4.096)=0,6563\); \(F=0,1539+0,3281=0,4820\).

So với cấu hình cố định, phương án theo quy tắc tăng CPU cấp phát nhưng giảm RAM. Phần RAM làm F giảm khoảng 0,094; phần CPU làm F tăng khoảng 0,047; P95 giảm nhẹ làm F giảm thêm khoảng 0,003. Tổng hợp lại, F giảm 0,050 (0,532 xuống 0,482). RAM đỉnh backend cũng giảm từ 647,8 xuống 313,5 MB. Một giả thuyết là giới hạn RAM thấp hơn làm JVM thu gom rác thường xuyên hơn, từ đó giảm bộ nhớ thực dùng. Tuy nhiên, đồ án chưa thu thập GC log để kiểm chứng cơ chế này; hiện chỉ có thể xem đây là hướng giải thích cần khảo sát thêm.

Tuy nhiên, chênh lệch P95 chỉ ~2% và nằm trong nhiễu (cố định 151,03–169,51; quy tắc 150,30–158,76), nên **không thể khẳng định quy tắc nhanh hơn** nếu chỉ nhìn P95. Khác biệt chắc chắn nằm ở **tài nguyên cấp phát** và **F**, không phải tốc độ.

#### 3.6.4.2. PSO so với hai phương án

Cấu hình GBest (2,75 core / 1792 MB) được chạy lại 10 lần độc lập:

| Chỉ số | Cố định | Quy tắc | PSO (validate 10 lần) |
|---|---|---|---|
| F trung bình ± SD | 0,532 ± 0,005 | 0,482 ± 0,003 | **0,437 ± 0,005** |
| Vector nghiệm | 3,00c/3072MB | 3,75c/1536MB | **2,75c/1792MB** |
| P95 trung bình | 157,04 ms | 153,88 ms | 156,03 ms |
| P95 median | 155,68 ms | 152,57 ms | 156,06 ms |
| P95 min–max | 151,03–169,51 ms | 150,30–158,76 ms | 149,61–162,36 ms |
| OOM | 0 | 0 | 0 |
| Khả thi | 10/10 | 10/10 | 10/10 |

Phân rã F của PSO (dùng P95 trung bình 156,03 ms): \(L_{norm}=156,03/500=0,3121\); \(R_{norm}=0,5(2,75/4+1,792/4,096)=0,5625\); \(F=0,1560+0,2813=0,437\). Lần đo GBest đơn lẻ có P95=162,85 ms cho F=0,4441; giá trị trung bình 10 lần (0,437) là con số dùng để so sánh.

PSO đạt F thấp nhất (0,437), tiếp theo là phương án quy tắc (0,482) và cố định (0,532). Phần lớn chênh lệch đến từ lượng tài nguyên cấp phát, đặc biệt là CPU; P95 của PSO không thấp nhất. Trung bình P95 của PSO là 156,03 ms, gần với cấu hình cố định (157,04 ms) và cao hơn nhẹ phương án quy tắc (153,88 ms).

Kiểm định Mann–Whitney U, dựa trên thứ hạng [6], cho các cặp PSO–quy tắc, PSO–cố định và quy tắc–cố định lần lượt có p=0,52; 0,85 và 0,14. Với mức ý nghĩa 0,05, chưa có bằng chứng về khác biệt P95. Trong khi đó, F của PSO thấp hơn có ý nghĩa thống kê (p=0,0002); kết quả này chủ yếu phản ánh mức cấp phát thấp hơn, không phải thời gian phản hồi được cải thiện. So với quy tắc, PSO giảm khoảng 14,3% tài nguyên chuẩn hóa.

Cả ba phương án đều đạt khoảng 20,01 rps, tương ứng tải mục tiêu của kịch bản; đây không phải phép đo thông lượng tối đa. PSO mới thực hiện 24 evaluation thay vì ngân sách 80 evaluation dự kiến, dù GBest đã được validation 10 lần.

#### 3.6.4.3. Chi phí tối ưu có đáng?

Tài nguyên chuẩn hóa được tính theo \(R = 0,5 × (CPU/4 + RAM/4096)\). Với GBest, \(R_{PSO}=0,5625\); phương án quy tắc đạt \(R=0,6563\), còn cố định đạt \(R=0,750\).

Công thức hoàn vốn (theo giờ vận hành), dùng **tỷ lệ** tiết kiệm:

\[ T_{hoàn vốn} = T_{tìm kiếm} / (ΔR / R_{baseline}) = T_{tìm kiếm} / (1 - R_{PSO}/R_{baseline}) \]

| Đối chứng | Tỷ lệ tiết kiệm R | Hoàn vốn (24 eval, 1,35 h) | Hoàn vốn (80 eval, 4,4 h) |
|---|---|---|---|
| Quy tắc | 14,3% | 1,35 / 0,143 ≈ **9,4 h** | 4,4 / 0,143 ≈ **30,8 h** |
| Cố định | 25,0% | 1,35 / 0,250 ≈ **5,4 h** | 4,4 / 0,250 ≈ **17,6 h** |

Ghi chú: (i) phương án cố định không có chi phí tìm kiếm nên chỉ dùng làm mốc tài nguyên, không phải một phương án "tìm kiếm"; (ii) công thức giả định mỗi eval tiêu tốn tài nguyên xấp xỉ mức baseline và quy đổi tài nguyên chuẩn hóa, không phải chi phí tiền tệ.

Theo phép quy đổi này, mức tiết kiệm 14,3% so với quy tắc tương ứng thời gian hoàn vốn ước tính 9,4 giờ với 24 evaluation hoặc 30,8 giờ với 80 evaluation. Quy tắc chỉ cần khoảng 197 giây để hiệu chuẩn, nên PSO có lợi hơn khi hệ thống chạy đủ lâu. Đây chỉ là ước lượng theo mức tài nguyên chuẩn hóa, không phải chi phí kinh tế. Ngoài ra, quá trình tìm kiếm tạo tải thật và có thể chưa sinh được GBest nếu bị dừng giữa chừng; vì vậy, nên chạy PSO ngoại tuyến trước khi triển khai.

### 3.6.5. Các nguy cơ ảnh hưởng đến tính giá trị

- Máy chủ dùng chung, không cô lập đĩa và mạng; tải nền có thể khác giữa các phương án dù `load1` được ghi nhận.
- MySQL không khởi động lại giữa các evaluation, nên trạng thái buffer pool có thể thay đổi theo thứ tự đo.
- Mỗi candidate trong vòng PSO chỉ được đo một lần; phương án quy tắc cũng dùng một lần hiệu chuẩn. Nhiễu của phép đo có thể ảnh hưởng thứ hạng.
- PSO dừng ở 24 evaluation, thấp hơn ngân sách 80; GBest đã validation 10 lần nhưng chưa thể xem là hội tụ đầy đủ.
- Slice có giới hạn CPU 500% và bao gồm ActiveMQ 0,5 core; ngân sách 4 core/4096 MB trong hàm mục tiêu chỉ áp dụng cho backend và MySQL.
- SLO 500 ms, tải 20 rps và dữ liệu seed tổng hợp chỉ đại diện cho kịch bản này. Chưa có capacity test hoặc kết quả ở mức tải khác.
- Endpoint `/room/rent-home` có truy vấn N+1; đây là bottleneck chung và có thể ảnh hưởng P95 của cả ba phương án.

## 3.7. Kết luận chương 3

Trong điều kiện tải 20 rps, cả ba phương án đều đạt thông lượng mục tiêu, không ghi nhận OOM và có 10/10 lần validation khả thi. PSO đạt F trung bình 0,437, thấp hơn quy tắc (0,482) và cố định (0,532). Mức giảm này chủ yếu phản ánh lượng tài nguyên cấp phát thấp hơn; kiểm định không cho thấy P95 của ba phương án khác biệt có ý nghĩa thống kê.

Đổi lại, quá trình tìm kiếm 24 evaluation mất khoảng 1,35 giờ và chưa đạt ngân sách 80 evaluation ban đầu. Kết quả vì thế cho thấy tiềm năng tiết kiệm tài nguyên trong bối cảnh khảo sát, nhưng chưa đủ để khẳng định PSO hội tụ hoặc hiệu quả tương tự trên tải và máy chủ khác.

---

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## Kết luận

Đồ án đã mô hình hóa việc phân bổ CPU/RAM cho backend và MySQL thành bài toán tối ưu bốn chiều, triển khai bộ đánh giá trên stack Docker clone và so sánh PSO với hai phương án đối chứng. Với dữ liệu thu được, cấu hình GBest đã validation 10 lần có F trung bình 0,437 và tiết kiệm khoảng 14,3% tài nguyên chuẩn hóa so với phương pháp theo quy tắc. P95 không khác biệt có ý nghĩa thống kê giữa ba phương án; do đó, kết quả ủng hộ nhận định PSO giúp giảm mức cấp phát trong khi giữ độ trễ ở mức tương đương, không phải làm hệ thống nhanh hơn.

Kết luận này có phạm vi giới hạn: PSO mới chạy 24 evaluation, thực nghiệm chỉ dùng một mức tải trên một máy chủ dùng chung. Thời gian tìm kiếm ước tính 1,35 giờ cho 24 evaluation và khoảng 4,4 giờ cho 80 evaluation. Ước lượng hoàn vốn 9,4–30,8 giờ so với quy tắc chỉ mang tính quy đổi theo tài nguyên chuẩn hóa, không phải phân tích chi phí tiền tệ.

## Hướng phát triển

- Chạy đủ ngân sách 80 evaluation và bổ sung các mức tải thấp, trung bình, cao.
- Mở rộng ràng buộc khả thi (ví dụ giới hạn thời gian chạy, nhiệt độ, nhiều mức SLA).
- Đưa ActiveMQ vào ngân sách hoặc mô hình nhiều Container hơn.
- Tự động hóa dashboard Grafana từ kết quả JSONL.
- Nghiên cứu PSO đa mục tiêu (chi phí, latency, ổn định) và so sánh với GA/ACO.

---

# TÀI LIỆU THAM KHẢO

[1] J. Kennedy and R. C. Eberhart, “Particle swarm optimization,” in *Proc. IEEE Int. Conf. Neural Networks*, vol. 4, Perth, Australia, 1995, pp. 1942–1948, doi: 10.1109/ICNN.1995.488968.

[2] M. Clerc and J. Kennedy, “The particle swarm—Explosion, stability, and convergence in a multidimensional complex space,” *IEEE Trans. Evol. Comput.*, vol. 6, no. 1, pp. 58–73, Feb. 2002, doi: 10.1109/4235.985692.

[3] X. Chen and S. Xiao, “Multi-objective and parallel particle swarm optimization algorithm for container-based microservice scheduling,” *Sensors*, vol. 21, no. 18, Art. no. 6212, 2021, doi: 10.3390/s21186212.

[4] Docker, “Resource constraints,” *Docker Engine Documentation*. [Online]. Available: https://docs.docker.com/engine/containers/resource_constraints/. [Accessed: Nov. 27, 2026].

[5] T. Heo, “Control Group v2,” *The Linux Kernel Documentation*. [Online]. Available: https://docs.kernel.org/admin-guide/cgroup-v2.html. [Accessed: Nov. 27, 2026].

[6] H. B. Mann and D. R. Whitney, “On a test of whether one of two random variables is stochastically larger than the other,” *Ann. Math. Statist.*, vol. 18, no. 1, pp. 50–60, Mar. 1947, doi: 10.1214/aoms/1177730491.

[7] Grafana Labs, “Constant arrival rate,” *Grafana k6 Documentation*. [Online]. Available: https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/constant-arrival-rate/. [Accessed: Nov. 27, 2026].

[8] Nhóm thực hiện, “P0 — Môi trường đo và baseline,” tài liệu thực nghiệm nội bộ của đồ án, 2026. [Online]. Available: `docs/research/01-environment.md`.

---

# PHỤ LỤC

## A. Cấu hình thực nghiệm

- `experiments/config.yaml` (version 3): SLO 500 ms, target 20 rps, 4 chiều, swarm 10, iterations 8, seed 42.
- `experiments/pso/runner.py`: PSO, fixed, rule, validate.
- `experiments/load/steady.js`: warmup 60 s + steady 120 s.
- `experiments/stack/docker-compose.exp.yml`: stack clone.
- `experiments/stack/isolate.sh`: slice `rental-exp.slice`.

## B. Lệnh tái lập

```bash
# Trên VPS, tại ~/Quoc/Managerment-rent-room
bash experiments/stack/stack.sh probe
EXP_SLICE_CPU_QUOTA=500% bash experiments/stack/stack.sh slice-create
EXP_ISOLATE=1 bash experiments/stack/stack.sh up
bash experiments/stack/stack.sh seed
bash experiments/stack/stack.sh smoke
python3 experiments/pso/runner.py --dry-run
python3 experiments/pso/runner.py --method fixed --runs 10
python3 experiments/pso/runner.py --method rule --runs 10
python3 experiments/pso/runner.py --method pso --max-evals 24
python3 experiments/pso/runner.py --method validate --runs 10
bash experiments/stack/stack.sh results
bash experiments/stack/stack.sh down
```

PSO phải chạy trước `validate`, vì bước validation đọc GBest mới nhất. Raw data được lưu trong `experiments/results/raw/` và không được quản lý bằng Git.

## C. Bảng quy đổi độ nhạy của F

| Thay đổi | Ảnh hưởng F |
|---|---|
| 1 ms P95 | 0,001 |
| 128 MB | 0,0078 (~7,8 ms) |
| 0,25 core | 0,0156 (~15,6 ms) |
| 1 ms vượt SLA | 0,002 |
| 1 OOM | +100 |

F hiện nằm trong khoảng 0,48–0,53; nhiễu 10 ms P95 làm F đổi 0,01, cùng bậc với khác biệt P95 giữa cố định và quy tắc (~3 ms). Vì vậy cần kiểm định thống kê, không chỉ so sánh một lần đo.
