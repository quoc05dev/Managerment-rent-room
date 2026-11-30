# P4 — Giải thích biến và công thức

> Mục đích: đọc xong tài liệu này, mở một dòng kết quả PSO ra là hiểu ngay
> `x`, `F`, `p95`, `oom` nghĩa là gì, lấy từ đâu, và vì sao cấu hình này thắng
> cấu hình kia — không cần mở code.
>
> Số liệu ví dụ lấy từ lần chạy thật ngày 2026-11-21 (2 evaluation).

---

## 0. Đọc nhanh trong 60 giây

1. PSO đang tìm **4 con số**: CPU và RAM của `backend`, CPU và RAM của `mysql`.
2. Mỗi bộ 4 số được **đo thật** bằng một lần chạy tải (gọi là một *evaluation*).
3. Từ lần đo đó chỉ lấy **3 thứ** đi vào công thức: `p95`, `oom`, và chính bộ 4 số.
4. Công thức `F` càng **nhỏ càng tốt**. PSO lặp lại để tìm `F` nhỏ hơn.
5. Mọi chỉ số khác (`error_rate`, `throttle`, `cpu_used`, `host_load1`, …) **không**
   đi vào `F`; chúng là *cảm biến chẩn đoán*, dùng khi kết quả trông lạ.

Nếu chỉ nhớ một câu: **PSO tối thiểu hoá tài nguyên, chịu phạt nếu P95 vượt SLO
hoặc có OOM.**

---

## 1. Công thức

### 1.1 Công thức duy nhất

```
F(x) = α · L_norm + β · R_norm + γ · P_SLA
```

### 1.2 Ý nghĩa từng thành phần

| Ký hiệu | Công thức | Nghĩa | Giá trị hiện tại |
|---|---|---|---|
| `x` | `[cpu_be, mem_be, cpu_db, mem_db]` | Bộ 4 số PSO đang thử | biến đổi |
| `L_norm` | `p95 / L_SLA` | Độ trễ chuẩn hoá theo SLO | ~0,33–0,36 |
| `R_norm` | `½ · (ΣCPU/CPU_avail + ΣRAM/RAM_avail)` | Tài nguyên đã dùng, chuẩn hoá | ~0,73–0,78 |
| `P_SLA` | `max(0, (p95−L_SLA)/L_SLA) + w_oom · n_OOM` | Phạt khi vượt SLO hoặc OOM | 0 nếu đạt |
| `α`, `β` | hằng số | Trọng số giữa độ trễ và tài nguyên | 0,5 và 0,5 |
| `γ` | hằng số | Trọng số của phần phạt | 1,0 |
| `L_SLA` | hằng số | P95 mục tiêu | 500 ms |
| `CPU_avail` | hằng số | Ngân sách CPU của cả cụm | 4,0 core |
| `RAM_avail` | hằng số | Ngân sách RAM của cả cụm | 4096 MB |
| `w_oom` | hằng số | Mức phạt một lần OOM | 100 |

### 1.3 Vì sao chia 3 phần

- `L_norm` một mình sẽ luôn thích cấu hình to nhất (nhanh nhất).
- `R_norm` một mình sẽ luôn thích cấu hình nhỏ nhất (rẻ nhất).
- `P_SLA` là **hàng rào**: nếu P95 vượt 500 ms hoặc có OOM, `F` tăng vọt, đẩy
  cấu hình đó ra khỏi vùng tốt.

Ba phần cộng lại tạo trade-off: **rẻ nhất có thể, miễn là còn đạt SLO và không OOM**.

### 1.4 Vì sao `L_norm` và `R_norm` cùng thang

- `p95 = 500` → `L_norm = 1,0`.
- Dùng hết 4 core và 4096 MB → `R_norm = 1,0`.

Nhờ vậy `α` và `β` so sánh được trực tiếp: `α = β = 0,5` nghĩa là "chậm gấp đôi
SLO" bị phạt ngang với "dùng gấp đôi ngân sách".

`P_SLA` thì khác: nó **không** bị chặn ở 1. Vượt SLO 10% → +0,1. Một lần OOM →
+100, tức là chắc chắn thua mọi cấu hình không OOM.

---

## 2. Vector biến quyết định

### 2.1 Bốn chiều

```
x = {
  backend : [cpus, mem_mb],
  mysql   : [cpus, mem_mb]
}
```

Đây là 2 container có tải thật. `activemq` không phải biến vì nó idle.

### 2.2 Miền tìm kiếm và bước nhảy

| Biến | Min | Max | Bước | Số giá trị |
|---|---|---|---|---|
| `cpus` | 0,50 | 4,00 | 0,25 core | 15 |
| `mem_mb` | 768 | 4096 | 128 MB | 27 |

Mỗi container có `15 × 27 = 405` tổ hợp; cả hai container là `405² ≈ 164.000`
tổ hợp trước khi tính ràng buộc ngân sách. Đây là lý do dùng PSO thay vì duyệt hết.

### 2.3 Ràng buộc ngân sách

```
cpus_backend + cpus_mysql  ≤ 4,0 core
mem_backend  + mem_mysql   ≤ 4096 MB
```

Ràng buộc này được áp **ngay từ lúc sinh hạt** và **sau mỗi bước bay** bằng
`repair()` (xem §6.3). Vì vậy mọi `x` trong log đều hợp lệ.

### 2.4 Ví dụ thật

| | backend | mysql | ΣCPU | ΣRAM |
|---|---|---|---|---|
| p0 | 2,50c / 768 MB | 1,25c / 1408 MB | 3,75 | 2176 MB |
| p1 | 1,75c / 1792 MB | 2,00c / 768 MB | 3,75 | 2560 MB |

Cả hai đều dưới ngân sách.

---

## 3. Các chỉ số: 3 nhóm

### 3.1 Bảng tổng

| Nhóm | Chỉ số | Vào `F`? | Lấy từ đâu |
|---|---|---|---|
| **A. Biến** | `cpus`, `mem_mb` của backend và mysql | Có, qua `R_norm` | PSO sinh ra |
| **B. Đo cho F** | `p95_ms` | Có, qua `L_norm` và `P_SLA` | k6, phase `steady` |
| | `oom` | Có, qua `P_SLA` | cgroup `memory.events` |
| **C. Chẩn đoán** | `error_rate` | Không (là ràng buộc) | k6, phase `steady` |
| | `throughput_rps` | Không | `requests / 120 s` |
| | `rps` | Không | k6 tự tính (chia 180 s) |
| | `cpu_used` | Không | cgroup `cpu.stat` |
| | `mem_peak_mb` | Không | cgroup `memory.current` |
| | `throttled_ratio` | Không | cgroup `cpu.stat` |
| | `restarts`, `healthy` | Không (là ràng buộc) | Docker, `/health` |
| | `host_load1` | Không | `/proc/loadavg` của host |
| | `elapsed_s` | Không | đồng hồ runner |

### 3.2 Giải thích các chỉ số nhóm B

**`p95_ms`** — 95% request trong phase `steady` nhanh hơn con số này. Đo ở phía
client (k6), không phải server. Đây là SLO chính vì phản ánh cảm nhận người dùng.

**`oom`** — số lần cgroup của container chạm trần bộ nhớ, đọc từ
`memory.events` trước và sau mỗi evaluation rồi lấy hiệu. Lưu ý: `oom` có thể
tăng **dù container không bị kill**; đó vẫn là dấu hiệu cấu hình RAM quá chặt.

### 3.3 Khi nào nhìn nhóm C

| Hiện tượng | Nhìn chỉ số |
|---|---|
| `F` cao bất thường | `p95_ms`, `oom` |
| `p95` cao nhưng CPU thấp | `cpu_used` (app có thể đang chờ DB/I/O) |
| `p95` cao và CPU sát trần | `throttled_ratio` |
| Nghi k6 không gánh nổi tải | `throughput_rps` (phải ≈ 20) |
| Kết quả lần này khác lần trước | `host_load1` |
| Nghi container chết rồi tự lên | `restarts`, `healthy` |

---

## 4. Một evaluation diễn ra thế nào

### 4.1 Mười bước

| Bước | Việc làm | File |
|---|---|---|
| 1 | Đọc cấu hình | `experiments/config.yaml` |
| 2 | Sinh 10 hạt ngẫu nhiên, sửa cho hợp ngân sách | `runner.py:394`, `:234` |
| 3 | Gọi `evaluate(x)` | `runner.py:294` |
| 4 | `docker update --cpus --memory` + restart backend | `runner.py:245` |
| 5 | Chờ `/health` trả 200 (tối đa 90 s) | `runner.py:106` |
| 6 | Chạy warmup 60 s + steady 120 s ở 20 rps | `runner.py:253`, `load/steady.js` |
| 7 | Đọc cgroup mỗi 1 s, đếm OOM | `runner.py:126`, `:177` |
| 8 | Tính `F` | `runner.py:335` |
| 9 | Cập nhật `pbest`, `gbest` | `runner.py:439-446` |
| 10 | Lặp hoặc dừng, ghi kết quả | `runner.py:417-450` |

### 4.2 Pseudocode

```python
def evaluate(x):
    apply_config(x)                  # docker update + restart
    if not wait_health():            # 90 s, thoát sớm nếu OOMKilled
        return error_metrics()
    before = oom_snapshot()
    sampler.start()                  # đọc cgroup mỗi 1 s
    k6 = run_steady_load()           # warmup 60 s + steady 120 s
    sampler.stop()
    after = oom_snapshot()
    return {
        "p95_ms": k6.p95,
        "error_rate": k6.error_rate,
        "requests": k6.requests,
        "throughput_rps": k6.requests / 120,
        "cpu_used": sampler.cpu_used,
        "mem_peak_mb": sampler.mem_peak,
        "throttled_ratio": sampler.throttled,
        "oom": after.oom - before.oom,
        "restarts": after.restarts - before.restarts,
    }
```

### 4.3 Thời gian

Mỗi evaluation thực đo: **195–201 s** (khoảng 3,3 phút), gồm restart, warmup
60 s, steady 120 s và thời gian đọc số. 80 evaluation ≈ **4,5–5 giờ**.

### 4.4 Hai nhánh lỗi

- **Không healthy** (backend không lên, hoặc bị OOMKilled): `evaluate` trả
  `p95 = ∞`, `F = ∞`. Cấu hình đó bị loại ngay, không tốn 120 s chạy tải.
- **OOM trong lúc chạy tải**: `oom > 0` → `P_SLA` cộng 100 → `F` tăng vọt.

---

## 5. Tính `F` bằng tay

### 5.1 Cấu hình p0

```
x      = backend 2,50c / 768 MB, mysql 1,25c / 1408 MB
p95    = 178,00 ms
oom    = 0
```

```
L_norm = 178 / 500
       = 0,3560

R_norm = 0,5 × ( (2,50 + 1,25)/4,0 + (768 + 1408)/4096 )
       = 0,5 × ( 0,9375 + 0,53125 )
       = 0,7344

P_SLA  = max(0, (178 − 500)/500) + 100 × 0
       = 0

F      = 0,5 × 0,3560 + 0,5 × 0,7344 + 1,0 × 0
       = 0,5452
```

Khớp đúng `F=0.545191888` trong log.

### 5.2 Cấu hình p1

```
x      = backend 1,75c / 1792 MB, mysql 2,00c / 768 MB
p95    = 165,30 ms
oom    = 0
```

```
L_norm = 165,30 / 500 = 0,3306
R_norm = 0,5 × ( 3,75/4 + 2560/4096 )
       = 0,5 × ( 0,9375 + 0,625 )
       = 0,7813
F      = 0,5 × 0,3306 + 0,5 × 0,7813 = 0,5559
```

### 5.3 Vì sao p1 nhanh hơn mà vẫn thua

p1 giảm P95 được **12,7 ms** nhưng tăng RAM **384 MB**. Quy ra `F`:

- giảm 12,7 ms → `−0,0127`
- tăng 384 MB → `+0,0234` (vì `β·ΔRAM/RAM_avail = 0,5 × 384/4096`)

Tăng nhiều hơn giảm, nên `F` cao hơn. Với trọng số hiện tại, **1 ms P95 đáng giá
khoảng 8 MB RAM**. Đây là lý do p1 thua p0 dù nhanh hơn.

### 5.4 Bảng quy đổi độ nhạy

| Thay đổi | Δ`F` | Tương đương |
|---|---|---|
| 1 ms P95 (dưới SLO) | 0,001 | — |
| 128 MB RAM | 0,0156 | ~15,6 ms |
| 0,25 core | 0,0313 | ~31 ms |
| 1 ms P95 **vượt** SLO | 0,002 | gấp đôi 1 ms dưới SLO |
| 1 lần OOM | +100 | loại ngay |

### 5.5 Vì sao `F` chênh lệch rất nhỏ

Với dữ liệu hiện tại, `F` chỉ nằm trong khoảng **0,53–0,57**. Nghĩa là:

- P95 đang thấp hơn SLO rất nhiều, nên `P_SLA = 0`;
- `F` gần như chỉ còn `0,5·L_norm + 0,5·R_norm`;
- nhiễu đo 10 ms P95 làm `F` đổi 0,01 — **bằng đúng khoảng cách giữa p0 và p1**.

Hệ quả: chênh lệch giữa các candidate phải được kiểm định thống kê, không thể
nhìn một lần chạy mà kết luận. Đây là lý do thiết kế có lặp lại và
Kruskal–Wallis/Mann–Whitney.

---

## 6. Vòng PSO

### 6.1 Khởi tạo

- 10 hạt (`swarm = 10`), mỗi hạt là một bộ 4 số ngẫu nhiên trong miền.
- Mỗi hạt được `repair()` để chắc chắn hợp ngân sách.
- `pbest_i = x_i`, `gbest = hạt có F nhỏ nhất`.

### 6.2 Cập nhật vận tốc

Với từng chiều:

```
v ← w·v + c1·r1·(pbest − x) + c2·r2·(gbest − x)
x ← x + v
```

| Số hạng | Ý nghĩa | Giá trị |
|---|---|---|
| `w·v` | quán tính, giữ hướng bay cũ | `w = 0,72` |
| `c1·r1·(pbest−x)` | học từ kinh nghiệm **cá nhân** | `c1 = 1,49` |
| `c2·r2·(gbest−x)` | học từ kinh nghiệm **đàn** | `c2 = 1,49` |
| `r1`, `r2` | ngẫu nhiên đều trong `[0,1]` | mỗi lần mỗi khác |

Vận tốc bị chặn ở `vmax = 20%` độ rộng miền: CPU tối đa 0,70 core/bước, RAM
tối đa 665,6 MB/bước.

### 6.3 `repair()` — bước không có trong lý thuyết

Sau mỗi lần bay, `repair()` làm 4 việc:

1. Kẹp từng chiều vào `[min, max]`.
2. Nếu tổng vượt ngân sách, **co tất cả theo cùng tỉ lệ**.
3. **Làm tròn xuống** theo bước: CPU về bội số 0,25; RAM về bội số 128.
4. Nếu vẫn vượt, trừ dần một bước ở container đang lớn nhất.

Vì bước 3 làm tròn xuống, giá trị thực luôn **nhỏ hơn hoặc bằng** giá trị PSO
muốn thử. Đây là lý do trong log toàn số tròn.

### 6.4 Cập nhật `pbest` và `gbest`

```
nếu F(x) < F(pbest_i):  pbest_i = x
nếu F(x) < F(gbest):    gbest   = x
```

`pbest` là kỷ lục của từng hạt; `gbest` là kỷ lục của cả đàn.

### 6.5 Điều kiện dừng

- Đủ `max_evals = 80`.
- Hoặc `gbest` không cải thiện trong `stall_iterations = 3` vòng.
- Số vòng: `iterations = 8` (1 vòng khởi tạo + 7 vòng lặp).

### 6.6 Đếm evaluation

`10 hạt × 8 vòng = 80 evaluation`. Nếu dừng sớm, con số thực ghi ở
`evaluations` trong file `gbest-*.json`.

---

## 7. Đọc kết quả

### 7.1 Một dòng JSONL (rút gọn)

`experiments/results/raw/pso-*.jsonl`:

```json
{"ts":"2026-11-21T15:23:52+00:00","iteration":0,"particle":0,
 "x":{"backend":[2.5,768],"mysql":[1.25,1408]},
 "metrics":{"p95_ms":178.004388,"error_rate":0,"rps":13.33,
   "throughput_rps":20.01,"requests":2401,
   "cpu_used":{"backend":0.804,"mysql":0.498},
   "mem_peak_mb":{"backend":312.1,"mysql":550.9},
   "throttled_ratio":{"backend":0.0936,"mysql":0.0029},
   "oom":0,"oom_kill":0,"restarts":0,"healthy":true,"elapsed_s":195.1},
 "F":0.545191888,"feasible":true}
```

`throughput_rps` do runner hiện tại tính thêm; lần chạy 2 eval đầu chưa có trường
này, khi đó dùng `requests / 120`.

### 7.2 Từng trường

| Trường | Nghĩa | Dùng để |
|---|---|---|
| `iteration`, `particle` | vòng thứ mấy, hạt thứ mấy | truy vết |
| `x` | bộ 4 số đã thử | biến quyết định |
| `p95_ms` | P95 client | vào `F` |
| `oom` | số lần chạm trần RAM | vào `F` |
| `F` | điểm | so sánh |
| `feasible` | đạt SLO, không OOM, không lỗi | **chỉ ghi log** |
| `error_rate` | tỉ lệ request lỗi | ràng buộc |
| `throughput_rps` | `requests / 120` | kiểm tra tải |
| `rps` | k6 tự tính trên 180 s | bỏ qua |
| `cpu_used` | core thực dùng | chẩn đoán |
| `mem_peak_mb` | đỉnh RAM | chẩn đoán |
| `throttled_ratio` | tỉ lệ thời gian bị bóp CPU | chẩn đoán |
| `restarts`, `healthy` | container có chết không | ràng buộc |
| `elapsed_s` | thời gian một evaluation | ngân sách |

### 7.3 Checklist một lần chạy có tin được không

- `healthy = true`
- `error_rate = 0`
- `oom = 0`
- `throughput_rps ≈ 20`
- `host_load1` không quá cao (ghi ở file `gbest-*.json`)

Sai một mục thì kết quả của evaluation đó nên bị loại hoặc chạy lại.

### 7.4 File `gbest-*.json`

```json
{"gbest":{"backend":[2.5,768],"mysql":[1.25,1408]},
 "gbest_F":0.545191888,
 "evaluations":2,
 "host_load1_end":6.23,
 "log":"pso-20261121T222037.jsonl"}
```

Đây là kết quả cuối: cấu hình tốt nhất, điểm, số evaluation đã dùng, tải host
lúc kết thúc, và tên file log chi tiết.

---

## 8. Lý thuyết ↔ code

| Lý thuyết | Code |
|---|---|
| Quần thể hạt | `particles = [init_particle() ...]` — `runner.py:394` |
| Hàm fitness | `fitness()` — `runner.py:335` |
| Đánh giá một hạt | `evaluate()` — `runner.py:294` |
| Cập nhật vận tốc | `runner.py:424-434` |
| Cập nhật pbest/gbest | `runner.py:439-446` |
| Điều kiện dừng | `runner.py:417-450` |
| Xuất kết quả | `runner.py:452-464` |
| Miền và ràng buộc | `config.yaml` + `repair()` |

---

## 9. Những chỗ code chưa khớp thiết kế

Đây là các khóa có trong `config.yaml` nhưng **runner chưa đọc**. Cần biết để
không hiểu nhầm kết quả:

| Khóa | Trạng thái | Ảnh hưởng |
|---|---|---|
| `pso.validation_runs` | chưa dùng | chưa có bước chạy lại `gbest` để kiểm chứng |
| `pso.repetitions` | chưa dùng | mỗi candidate chỉ đo 1 lần |
| `slo.max_oom` | chưa dùng | `is_feasible` hard-code `oom == 0` |
| `methods.fixed`, `methods.rule` | chưa dùng | 2 baseline so sánh chưa chạy được |
| `baselines.grid_points`, `random_points` | chưa dùng | chưa có grid/random baseline |
| `budget.max_hours`, `per_eval_minutes` | chưa dùng | ngân sách chỉ chặn bằng `max_evals` |
| `fitness.sensitivity.gamma` | chưa dùng | chưa có phân tích độ nhạy |
| `load.ramp_seconds`, `rampdown_seconds` | chưa dùng | k6 chỉ có warmup + steady |
| `jvm.max_ram_percentage` | không đọc trong runner | giá trị nằm ở biến môi trường compose |

Thêm hai điểm hành vi cần nhớ:

1. `feasible` được ghi vào log nhưng **không** dùng để chọn `gbest`. `gbest`
   vẫn là hạt có `F` nhỏ nhất.
2. `error_rate` là **ràng buộc**, không phải chi phí: nó không cộng vào `F`.

---

## 10. Từ điển nhanh

| Thuật ngữ | Nghĩa |
|---|---|
| **Evaluation** | Một lần áp cấu hình + chạy tải + đo + tính `F` |
| **Swarm** | Số hạt trong quần thể (10) |
| **Iteration** | Một vòng bay của cả đàn (8) |
| **Pbest** | Vị trí tốt nhất từng hạt từng đạt |
| **Gbest** | Vị trí tốt nhất cả đàn từng đạt |
| **Feasible** | Đạt SLO, không OOM, không lỗi, healthy |
| **SLO** | Mục tiêu chất lượng; ở đây P95 ≤ 500 ms |
| **P95** | 95% request nhanh hơn ngưỡng này |
| **Warmup** | Giai đoạn làm nóng, không tính vào P95 |
| **Steady** | Giai đoạn đo chính thức |
| **OOM** | Hết bộ nhớ; cgroup chạm trần |
| **Throttle** | CPU bị bóp vì chạm trần `cpu.max` |
| **Cgroup v2** | Cơ chế kernel giới hạn tài nguyên container |
| **Throughput** | Số request thật mỗi giây trong phase steady |
| **Repair** | Hàm sửa vector cho hợp miền và ngân sách |
| **Snap** | Làm tròn vector về bước rời rạc |

---

## 11. File liên quan

| File | Nội dung |
|---|---|
| `experiments/config.yaml` | mọi tham số: miền, SLO, trọng số, ngân sách |
| `experiments/pso/runner.py` | toàn bộ vòng PSO và cách đo |
| `experiments/load/steady.js` | kịch bản tải warmup + steady |
| `docs/research/pso-flow.drawio` | sơ đồ luồng thực tế và đối chiếu lý thuyết |
| `docs/research/03-isolation.md` | stack clone, cgroup slice, cách chạy |
| `experiments/results/raw/` | dữ liệu thô JSONL/JSON (không commit) |
