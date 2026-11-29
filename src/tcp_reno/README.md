# TCP Reno — Hướng dẫn sử dụng module

Module `reno.py` hiện thực máy trạng thái điều khiển tắc nghẽn **TCP Reno cổ điển**, dùng cho đề 10: thay đổi cửa sổ và độ công bằng.

Module cập nhật `cwnd`, `ssthresh` và trạng thái theo ACK mới, ACK trùng hoặc timeout. Đây là lõi thuật toán để ghép vào mô hình mạng, chưa phải một TCP stack hoàn chỉnh.

## 1. Yêu cầu và import

Dùng Python 3.10 trở lên cho project. Module chỉ sử dụng thư viện chuẩn `dataclasses` và `math`, không cần cài gói bằng pip.

Đặt `README.md` và `reno.py` tại thư mục gốc repository. File chương trình sử dụng đặt cùng thư mục với `reno.py`:

```python
from reno import Reno

reno = Reno(cwnd=1.0, ssthresh=16.0)
```

Nếu giữ cấu trúc project có `src/reno.py`, dùng `from src.reno import Reno` trong chương trình chạy từ thư mục gốc.

**Mỗi flow TCP phải có một đối tượng Reno riêng.** ACK hoặc timeout của flow nào chỉ cập nhật đối tượng của flow đó. Các flow có thể dùng chung bottleneck nhưng không dùng chung trạng thái Reno.

## 2. Tham số và đơn vị

| Tên | Ý nghĩa | Đơn vị / điều kiện |
|---|---|---|
| `cwnd` | Cửa sổ điều khiển tắc nghẽn hiện tại | MSS; khởi tạo hữu hạn và ≥ 1; mặc định 1 |
| `ssthresh` | Ngưỡng Slow Start / Congestion Avoidance | MSS; khởi tạo hữu hạn và ≥ 2; mặc định 16 |
| `state` | Trạng thái hiện tại | `SS`, `CA` hoặc `FR` |
| `duplicate_acks` | Bộ đếm ACK trùng nội bộ | Do module cập nhật |
| `newly_acked_mss` | Lượng dữ liệu mới được ACK xác nhận | MSS; hữu hạn và > 0 |
| `flight_mss` | Dữ liệu đã gửi chưa được ACK tích lũy | MSS; hữu hạn và > 0 |

`state` ban đầu được tự xác định: `SS` nếu `cwnd < ssthresh`, ngược lại là `CA`. Khi dùng bình thường, chỉ truyền `cwnd` và `ssthresh` vào constructor, không tự sửa trạng thái hoặc bộ đếm ACK trùng.

Ví dụ nếu MSS = 1460 byte thì 8 segment đầy đủ tương đương 8 MSS = 11680 byte. Truyền `flight_mss=8`, **không truyền 11680**. Module không tự biết MSS bằng bao nhiêu byte.

`newly_acked_mss` là lượng dữ liệu mới được xác nhận, **không phải số hiệu ACK**. Trong mô hình đánh số segment đầy đủ, ACK tiến từ 5 lên 8 tương ứng `newly_acked_mss=3`. Nếu ACK tính theo byte, lấy số byte mới xác nhận chia cho MSS.

`cwnd` là giới hạn, còn `flight_mss` là lượng dữ liệu thực tế chưa được ACK; hai giá trị không nhất thiết bằng nhau. Cửa sổ nội bộ có thể có phần lẻ, không làm tròn sau mỗi ACK.

## 3. Các hàm gọi

### ACK mới

```python
event = reno.on_new_ack(newly_acked_mss=1)
```

Chỉ gọi khi ACK xác nhận thêm dữ liệu. Hàm đặt lại bộ đếm ACK trùng và cập nhật cửa sổ theo trạng thái hiện tại.

### ACK trùng

```python
event = reno.on_duplicate_ack(flight_mss=8)
```

Gọi đúng một lần cho mỗi ACK trùng hợp lệ. Bộ gửi phải phân loại ACK và loại bỏ ACK cũ/không hợp lệ trước khi gọi. Module không kiểm tra số hiệu ACK.

Nếu trả về `TRIPLE_DUPACK`, bộ gửi phải truyền lại segment chưa ACK cũ nhất. Module không tự thực hiện truyền lại.

### Timeout

```python
event = reno.on_timeout(
    flight_mss=8,
    same_segment_already_timed_out=False,
)
```

Chỉ gọi khi timer còn hiệu lực thực sự hết hạn và vẫn có dữ liệu chưa được ACK.

- `False`: đây là lần timeout đầu của segment đang xét; tính lại `ssthresh` từ FlightSize.
- `True`: chính segment đó đã từng timeout trước đó; giữ `ssthresh` hiện tại.

Bộ gửi theo dõi điều kiện này theo segment. Không dùng một cờ chung “flow đã từng timeout” để thay thế.

Các đầu vào số ngoài điều kiện ở bảng trên gây `ValueError`.

## 4. Giá trị trả về và hành vi

Đặt W = `cwnd`, S = `ssthresh`, F = `flight_mss`, N = `newly_acked_mss`. Các giá trị cửa sổ đều theo MSS.

| Giá trị trả về | Hành vi |
|---|---|
| `SS_ACK` | ACK mới trong Slow Start: W tăng `min(N, 1)`; chuyển CA nếu W đạt/vượt S |
| `CA_ACK` | ACK mới trong CA: W tăng `1/W` |
| `DUPACK` | ACK trùng thứ 1 hoặc 2 ngoài FR; chưa đổi W |
| `TRIPLE_DUPACK` | ACK trùng thứ 3: S = `max(F/2, 2)`; W = S + 3; vào FR |
| `EXTRA_DUPACK` | ACK trùng thêm trong FR: W tăng 1 |
| `RECOVERY_ACK` | ACK tiến lên trong FR: W = S; chuyển CA |
| `TIMEOUT` | W = 1; về SS; xóa bộ đếm ACK trùng; cập nhật S nếu cần |

Đọc trạng thái sau mỗi lời gọi:

```python
print(event, reno.cwnd, reno.ssthresh, reno.state)
```

Đây là **Reno cổ điển**: ACK tiến lên trong FR làm thoát phục hồi, kể cả partial ACK. Không coi hành vi này là NewReno. Khi W bằng S, module chọn Congestion Avoidance.

## 5. Ví dụ chạy thử độc lập

Lưu đoạn sau vào `demo_reno.py` cùng thư mục với `reno.py`:

```python
from reno import Reno


def show(event, controller):
    print(
        f"{event}: cwnd={controller.cwnd:.2f}, "
        f"ssthresh={controller.ssthresh:.2f}, "
        f"state={controller.state}"
    )


# Giả lập một thời điểm flow 1 đang ở CA.
flow_1 = Reno(cwnd=20, ssthresh=16)
flow_2 = Reno(cwnd=1, ssthresh=16)

# Ba ACK trùng; giả sử FlightSize vẫn là 20 MSS.
for _ in range(3):
    show(flow_1.on_duplicate_ack(flight_mss=20), flow_1)

# Một ACK trùng thêm trong Fast Recovery.
show(flow_1.on_duplicate_ack(flight_mss=20), flow_1)

# ACK tiến lên làm thoát Fast Recovery.
show(flow_1.on_new_ack(newly_acked_mss=1), flow_1)

# Flow 2 không bị cập nhật bởi các sự kiện của flow 1.
print(f"Flow 2: cwnd={flow_2.cwnd:.2f}")
```

Chạy trên Windows:

```powershell
py demo_reno.py
```

Linux/macOS dùng `python3 demo_reno.py`.

Kết quả:

```text
DUPACK: cwnd=20.00, ssthresh=16.00, state=CA
DUPACK: cwnd=20.00, ssthresh=16.00, state=CA
TRIPLE_DUPACK: cwnd=13.00, ssthresh=10.00, state=FR
EXTRA_DUPACK: cwnd=14.00, ssthresh=10.00, state=FR
RECOVERY_ACK: cwnd=10.00, ssthresh=10.00, state=CA
Flow 2: cwnd=1.00
```

Ví dụ chỉ minh họa API bằng các sự kiện giả định, chưa tạo hai luồng truyền gói hay đo fairness. Trong mô phỏng chính, sự kiện phải đến từ ACK/timer của mô hình mạng.

## 6. Trách nhiệm của phần tích hợp

Phần sender/receiver/mạng cần tự thực hiện:

1. Theo dõi sequence, ACK, outstanding và số lần truyền lại cho từng flow.
2. Phân biệt ACK mới, ACK trùng và ACK không hợp lệ; gọi đúng hàm Reno một lần cho mỗi sự kiện hợp lệ.
3. Quản lý timer, tính RTT/RTO, backoff và bỏ qua timer cũ đã bị vô hiệu hóa.
4. Truyền lại khi có `TRIPLE_DUPACK` hoặc timeout.
5. Gửi thêm dữ liệu theo cửa sổ mới và các giới hạn khác của mô hình. Với segment đầy đủ, dùng `floor(cwnd)` làm giới hạn số segment outstanding; giữ nguyên giá trị thực của `cwnd` trong module. Khi cửa sổ giảm dưới FlightSize, không gửi thêm dữ liệu mới cho đến khi đủ điều kiện; truyền lại xử lý riêng.
6. Ghi thời gian, `flow_id`, sự kiện, cửa sổ trước/sau và FlightSize để phân tích hoặc vẽ đồ thị.

Đối với nhiều luồng, dùng các đối tượng Reno riêng nhưng một mô hình bottleneck/queue chung để tạo cạnh tranh thực sự trong mô phỏng.

Module không bao gồm socket, bắt tay TCP, header, receiver window, SACK, ECN, bộ tính RTO, mô hình lỗi gói, xuất CSV hoặc tính throughput/goodput/fairness. Những phần đó do mô hình tích hợp cung cấp.

## 7. Những lỗi tích hợp cần tránh

- Dùng chung một đối tượng Reno cho nhiều flow.
- Truyền số byte vào tham số tính bằng MSS.
- Lấy số hiệu ACK làm `newly_acked_mss`.
- Dùng `cwnd` thay FlightSize mà không kiểm tra outstanding.
- Gọi `on_new_ack` nhiều lần cho một ACK tích lũy duy nhất để giả lập nhiều ACK.
- Cập nhật cửa sổ lần nữa bên ngoài module cho cùng sự kiện.
- Gọi timeout từ timer cũ hoặc khi không còn dữ liệu chưa ACK.
- Đổi quy tắc sang NewReno/CUBIC/BBR nhưng vẫn ghi biến thể là Reno cổ điển.

Tham chiếu thuật toán trong mã: [RFC 5681, mục 3.1 và 3.2](https://www.rfc-editor.org/rfc/rfc5681.html). Tài liệu này mô tả API và phạm vi của file `reno.py` được bàn giao; không khẳng định module là toàn bộ TCP theo RFC.
