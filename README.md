# BTL Mạng máy tính — TCP Reno

## 1. Mục tiêu
Nghiên cứu cơ chế điều khiển tắc nghẽn TCP Reno thông qua mô hình mạng có đường truyền nghẽn; khảo sát cửa sổ tắc nghẽn, thông lượng/goodput, RTT, mất gói và mức độ công bằng giữa các luồng.

## 2. Phạm vi thực hiện
- Tìm hiểu và kiểm chứng các cơ chế Slow Start, Congestion Avoidance, ssthresh, timeout, Fast Retransmit và Fast Recovery của TCP Reno.
- Xây dựng mô hình nguồn – router – đường nghẽn – router – đích.
- Thực hiện thí nghiệm một luồng và nhiều luồng trên cùng đường nghẽn.
- Thu thập dữ liệu, tính toán chỉ tiêu và trực quan hóa kết quả.

> Công cụ mô phỏng, phiên bản TCP Reno, thông số mạng và phương pháp đo sẽ được cả nhóm thống nhất trước khi triển khai. Không mặc định một công cụ hoặc tự thay đổi biến thể TCP khi chưa kiểm chứng.

## 3. Phân công nhóm (5 thành viên)
| Thành viên | Phụ trách | Sản phẩm chính |
|---|---|---|
| Người 1 | Cơ chế TCP Reno | Mô tả/cấu hình hoặc mã Reno; đồ thị cwnd và giải thích tăng giảm |
| Người 2 | Mô hình mạng | Mô hình chạy được, sơ đồ, thông số và hướng dẫn khởi chạy |
| Người 3 | Thí nghiệm một luồng | Kịch bản thay đổi băng thông, độ trễ hoặc mất gói; dữ liệu và nhận xét |
| Người 4 | Nhiều luồng và công bằng | Kịch bản cạnh tranh, số đo từng luồng, chỉ số Jain và phân tích |
| Người 5 | Đo lường và tích hợp | Quy ước log, CSV, script biểu đồ, bảng kết quả, README và kiểm thử tái lập |

Người 5 tham gia từ đầu để thống nhất định dạng dữ liệu. Mỗi thành viên chịu trách nhiệm viết phần báo cáo tương ứng với phần việc của mình.

## 4. Kịch bản thí nghiệm
1. Cấu hình cơ sở: một luồng TCP Reno.
2. Ảnh hưởng băng thông: thay đổi băng thông đường nghẽn, giữ các yếu tố khác cố định.
3. Ảnh hưởng độ trễ hoặc mất gói: thay đổi từng yếu tố trong mỗi lượt chạy.
4. Nhiều luồng: so sánh 1, 2, 4 luồng cùng chia sẻ đường nghẽn.
5. RTT không giống nhau: kịch bản mở rộng nếu đủ thời gian.

Các giá trị cụ thể sẽ được ghi trong `configs/` sau khi nhóm chốt thiết kế.

## 5. Chỉ tiêu và quy ước đo
- **cwnd:** ghi theo thời gian; thống nhất đơn vị byte hoặc MSS.
- **Goodput:** dữ liệu ứng dụng hữu ích nhận được trong một khoảng thời gian, không tính dữ liệu trùng do truyền lại.
- **Throughput:** ghi rõ tầng đo và việc có tính header/truyền lại hay không.
- **RTT:** lưu mẫu đo, đơn vị ms.
- **Mất gói:** phân biệt mất do hàng đợi đầy và mất do mô hình lỗi cấu hình.
- **Fairness:** tính từ thông lượng các luồng trong cùng khoảng đo.

Chỉ số công bằng Jain:
\[
J = \frac{(\sum_{i=1}^{n} x_i)^2}{n\sum_{i=1}^{n}x_i^2}
\]
Trong đó \(x_i\) là thông lượng của luồng thứ \(i\). Giá trị càng gần 1 biểu thị mức chia sẻ càng đồng đều.

## 6. Cấu trúc thư mục
- `docs/`: lý thuyết, kiến trúc và tài liệu tham khảo.
- `src/`: mã nguồn TCP Reno và mô hình mạng (nếu tự triển khai).
- `configs/`: cấu hình mô hình và tham số thí nghiệm.
- `experiments/`: kịch bản theo từng nhóm thí nghiệm.
- `scripts/`: công cụ chạy, thu thập, phân tích và vẽ biểu đồ.
- `results/`: dữ liệu thô, CSV và biểu đồ.
- `report/`: báo cáo và slide.

## 7. Quy trình làm việc Git
- Mỗi thành viên tạo branch riêng theo công việc, ví dụ `feat/tcp-reno`, `feat/network-model`, `exp/single-flow`.
- Commit ngắn gọn, mô tả đúng thay đổi.
- Không commit dữ liệu lớn, file sinh tự động, cache hoặc môi trường ảo.
- Tích hợp qua Pull Request; kiểm tra thay đổi trước khi merge vào `main`.
- Không đẩy dữ liệu thí nghiệm hoặc mã nguồn chưa được phép công khai nếu repository đang Public.

## 8. Trạng thái
Repository hiện là bộ khung ban đầu. Nhóm cần chốt công cụ mô phỏng, thông số cơ sở, cách ghi log và lịch chạy thí nghiệm trước khi điền mã nguồn thực tế.
