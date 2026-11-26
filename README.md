# Big-data

Đồ án môn dữ liệu lớn



\# Hướng Dẫn Tải Và Tổ Chức Dữ Liệu (Dataset Setup)



Dự án sử dụng bộ dữ liệu \*\*eCommerce Events History in Cosmetics Shop\*\* từ Kaggle (gồm 3 tháng: \*\*10, 11 và 12 năm 2019\*\*).  

Do dung lượng các file dữ liệu lớn (> 100 MB), thư mục `data/` đã được thêm vào `.gitignore` và không đẩy trực tiếp lên GitHub.



\---



\## 1. Thông tin bộ dữ liệu

\- \*\*Tên dataset:\*\* eCommerce Events History in Cosmetics Shop

\- \*\*Link Kaggle:\*\* https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop

\- \*\*Các file sử dụng:\*\*

&#x20; - `2019-Oct.csv`

&#x20; - `2019-Nov.csv`

&#x20; - `2019-Dec.csv`



\---



1\. Truy cập đường dẫn dataset trên Kaggle:  

&#x20;  `https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop`

2\. Đăng nhập tài khoản Kaggle (nếu chưa có thì đăng ký miễn phí).

3\. Chuyển sang tab \*\*Data\*\* (Data Explorer) ở bên dưới tiêu đề dataset.

4\. Chọn và tải lần lượt 3 file sau (nhấn biểu tượng \*\*Download\*\* bên cạnh từng file):

&#x20;  - `2019-Oct.csv`

&#x20;  - `2019-Nov.csv`

&#x20;  - `2019-Dec.csv`

&#x20;  \*(Lưu ý: Bạn có thể nhấn \*\*Download All\*\* để tải toàn bộ file `.zip`, sau đó giải nén và chỉ giữ lại 3 file trên).\*

5\. Di chuyển 3 file `.csv` vừa tải vào thư mục `data/raw/` trong dự án.



\---



