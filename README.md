# BigData Cosmetics

**Đề tài:** Xử lý và chuẩn hóa dữ liệu lớn hành vi mua sắm thương mại điện tử mỹ phẩm.

Đồ án môn Dữ liệu lớn, xây dựng pipeline batch Storage → Processing bằng PySpark, Spark SQL và Parquet. Dự án nạp dữ liệu CSV, kiểm tra chất lượng, chuẩn hóa, làm sạch, tổng hợp KPI, đo hiệu năng và tự động xuất báo cáo Word.

## 1. Công nghệ

| Thành phần | Phiên bản / công dụng |
| --- | --- |
| Python | 3.11 |
| Apache Spark / PySpark | 3.5.3 |
| Java | OpenJDK 17 |
| Spark SQL | Tổng hợp KPI |
| Apache Parquet | Lưu trữ dạng cột, phân vùng theo năm/tháng |
| Pandas, PyArrow | So sánh hiệu năng và bộ nhớ |
| Matplotlib, python-docx | Biểu đồ và báo cáo Word |
| Docker Desktop + WSL2 | Môi trường triển khai khuyến nghị trên Windows |

## 2. Hướng dẫn cài đặt (Windows 10/11)

**Ưu tiên chạy Docker.** Không cần cài Python, Java, Hadoop, Winutils hoặc tạo `.venv` trên máy host.

Chuẩn bị:

- [Git](https://git-scm.com/downloads).
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) sử dụng Linux containers với WSL2.
- RAM khuyến nghị 16 GB; dự trù ít nhất 10–15 GB đĩa trống cho dữ liệu và kết quả, cộng thêm dung lượng Docker image. Nhu cầu thực tế có thể lớn hơn khi benchmark.

Nếu chưa có WSL2, mở PowerShell với quyền Administrator và chạy:

```powershell
wsl --install
```

Khởi động lại Windows nếu được yêu cầu. Mở Docker Desktop, vào Settings → General và bật **Use the WSL 2 based engine** nếu chưa bật. Kiểm tra Docker đã chạy:

```powershell
docker --version
docker compose version
docker info
```

## 3. Clone project

Mở PowerShell hoặc terminal VS Code tại thư mục muốn lưu project:

```powershell
git clone <URL_REPOSITORY>
cd <TEN_THU_MUC_REPOSITORY>
```

Thay hai giá trị trong dấu `< >` bằng URL GitHub và tên thư mục repo thực tế. Nếu đã clone thì chỉ cần mở terminal tại thư mục chứa `compose.yaml` và `Dockerfile`.

Khi có code mới từ nhóm:

```powershell
git pull
```

Không chạy `git pull` khi đang có thay đổi chưa lưu mà bạn chưa xử lý.

## 4. Build Docker và chạy thử demo

Tại thư mục gốc project:

```powershell
docker compose build
```

Lần đầu cần Internet để tải image và thư viện. Docker tự cài Python 3.11, Java 17 và các dependencies trong `requirements.txt`.

Chạy thử toàn bộ pipeline trên dữ liệu giả:

```powershell
docker compose run --rm app
```

Lệnh mặc định tương đương `python run_pipeline.py --demo --quick` trong container. Không cần tải Kaggle để chạy demo.

Nếu chỉ muốn kiểm tra nạp dữ liệu, làm sạch và KPI (không đo benchmark):

```powershell
docker compose run --rm app python run_pipeline.py --demo --skip-benchmarks
```

Khi toàn bộ các bước hoàn thành, terminal in:

```text
Finished: /app/demo_out
```

Kết quả demo nằm trong `demo_out/` trên máy host, bao gồm `data/`, `results/` và `report/`. Báo cáo demo: `demo_out/report/BaoCao_BigData_Cosmetics.docx`.

**Không dùng số liệu demo để kết luận về dataset Kaggle thật.**

## 5. Chuẩn bị dataset thật

Dataset: **eCommerce Events History in Cosmetics Shop**.

Nguồn: https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop

Tải và giải nén đúng ba file CSV:

```text
data/
└── raw/
    ├── 2019-Oct.csv
    ├── 2019-Nov.csv
    └── 2019-Dec.csv
```

Nếu chưa có thư mục `data/raw`, tạo bằng:

```powershell
New-Item -ItemType Directory -Force data/raw
```

Không đổi tên file, không để file ZIP thay cho CSV. Không cần các tháng năm 2020. Dataset gốc không được đưa lên GitHub; mỗi thành viên tự tải. Không commit thông tin xác thực Kaggle.

## 6. Chạy dữ liệu thật

Sau khi demo thành công và đã đặt đủ ba CSV:

```powershell
docker compose run --rm app python run_pipeline.py
```

Lệnh trên tự chạy tuần tự tất cả các bước, đo benchmark, tạo hình và báo cáo Word. Không cần chạy lệnh tạo report lần nữa nếu pipeline đã kết thúc thành công.

Các chế độ khác (chọn một, không bắt buộc chạy cả ba):

| Mục đích | Lệnh |
| --- | --- |
| Chạy đầy đủ | `docker compose run --rm app python run_pipeline.py` |
| Chạy nhanh, benchmark một lượt sau warmup | `docker compose run --rm app python run_pipeline.py --quick` |
| Chỉ xử lý dữ liệu, KPI, hình và báo cáo; không đo benchmark | `docker compose run --rm app python run_pipeline.py --skip-benchmarks` |

Thành công khi terminal in `Finished: /app`. Chế độ `--quick` vẫn đọc dataset thật đầy đủ, không phải lấy mẫu dữ liệu. Để có kết quả thực nghiệm dùng trong báo cáo, ưu tiên chạy đầy đủ, không dùng `--quick`.

Nếu từng chạy benchmark với dataset hoặc luật khác, sao lưu/đổi tên thư mục `results/` cũ trước khi chạy lại để tránh report đọc nhầm số liệu cũ. Đặc biệt lưu ý khi dùng `--skip-benchmarks` vì lệnh này không tự xóa kết quả benchmark có sẵn.

## 7. Xem kết quả

Docker Compose gắn các thư mục dữ liệu và kết quả từ máy host vào `/app`, nên không cần vào container để lấy file.

| Đường dẫn trên máy | Nội dung |
| --- | --- |
| `data/lake/` | Parquet phân vùng theo năm và tháng nguồn |
| `data/clean/events/` | Dữ liệu hợp lệ đã chuẩn hóa |
| `data/clean/rejected/` | Bản ghi lỗi và lý do loại |
| `data/clean/duplicate_groups/` | Các nhóm bản ghi giống hệt nhau |
| `data/processed/` | Sáu bảng KPI Parquet |
| `data/benchmark/` | Dữ liệu trung gian phục vụ so sánh định dạng |
| `results/00_check_env/environment.json` | Thông tin môi trường |
| `results/03_aggregate/` | KPI dạng CSV |
| `results/04_benchmark/benchmarks.csv` | Kết quả benchmark E1–E5 |
| `results/04b_pandas_memory/memory.csv` | Kết quả đo RAM E6 |
| `results/05_make_figures/` | Biểu đồ PNG |
| `results/spark_events/` | Spark event logs |
| `report/BaoCao_BigData_Cosmetics.docx` | Báo cáo Word dữ liệu thật |

Mở báo cáo Word để kiểm tra bảng số liệu, biểu đồ và trạng thái các thí nghiệm. Nếu một bước chưa chạy, không được tự điền số liệu.

## 8. Chạy từng bước hoặc tạo lại báo cáo

Các lệnh dưới đây thao tác trên **dữ liệu thật**, không phải `demo_out/`. Chạy theo thứ tự và không chạy đồng thời nhiều pipeline trên cùng dữ liệu.

```powershell
docker compose run --rm app python jobs/00_check_env.py
docker compose run --rm app python jobs/01_ingest_to_lake.py
docker compose run --rm app python jobs/02a_profile_raw.py
docker compose run --rm app python jobs/02_clean.py
docker compose run --rm app python jobs/03_aggregate.py
docker compose run --rm app python jobs/04_benchmark.py
docker compose run --rm app python jobs/04b_pandas_memory.py
docker compose run --rm app python jobs/05_make_figures.py
docker compose run --rm app python scripts/build_report.py
```

Nếu chỉ muốn tạo lại biểu đồ và báo cáo từ kết quả đã có:

```powershell
docker compose run --rm app python jobs/05_make_figures.py
docker compose run --rm app python scripts/build_report.py
```

Đóng file Word trước khi tạo lại report để tránh lỗi file đang được sử dụng.

## 9. Cấu trúc project

```text
BigData_Cosmetics/
├── data/                 # CSV và dữ liệu xử lý (không commit dataset)
├── jobs/                 # PySpark: ingest, profiling, cleaning, KPI, benchmark
├── sql/                  # 6 truy vấn Spark SQL
├── scripts/              # Tải dataset tùy chọn, tạo báo cáo
├── tests/                # Sinh dữ liệu demo
├── results/              # CSV, JSON, biểu đồ và log
├── report/               # Báo cáo Word
├── demo_out/             # Kết quả chạy demo riêng biệt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── requirements.txt
├── run_pipeline.py
└── README.md
```

## 10. Quy trình xử lý và thực nghiệm

```mermaid
flowchart TD
    A[Raw CSV: Oct Nov Dec 2019] --> B[Data Lake Parquet]
    B --> C[Data Profiling]
    C --> D[Cleaning and Normalization]
    D --> E[Clean Events]
    D --> F[Rejected and Duplicate Groups]
    E --> G[Spark SQL KPI]
    E --> H[Performance Benchmark]
    G --> I[Charts and Word Report]
    H --> I
```

- Chuẩn hóa thời gian UTC, kiểu dữ liệu ID, giá, chuỗi phân loại; phân vùng theo tháng của tên file.
- Loại dòng sai timestamp, loại sự kiện không hợp lệ, ID bắt buộc không hợp lệ, giá âm hoặc không phân tích được. Giá 0 và trường thương hiệu/danh mục/phiên thiếu được giữ kèm cờ phù hợp; không tự suy diễn giá trị thiếu.
- Loại trùng chính xác trong một tháng, lưu nhóm trùng và bản ghi bị loại để đối soát. Kiểm tra `input = duplicates + rejected + clean`.
- KPI: theo ngày, giờ/thứ, loại sự kiện/tháng, thương hiệu, danh mục và phễu phiên mua sắm. Phễu dựa trên cùng người dùng, phiên, tháng và sản phẩm; view ≤ cart ≤ purchase. `purchase_value` là tổng giá ở sự kiện purchase, không phải doanh thu đã thanh toán.

| Mã | Thí nghiệm |
| --- | --- |
| E1 | CSV và Parquet |
| E2 | Có phân vùng và không phân vùng |
| E3 | Shuffle partitions và AQE |
| E4 | Số luồng CPU |
| E5 | Quy mô dữ liệu 1–3 tháng |
| E6 | RAM của Pandas và Spark |
| E7 | So sánh chính sách loại trùng / giữ bản ghi |

E2 đo dung lượng/tệp ứng viên theo bố cục lưu trữ, không đồng nghĩa số byte I/O thực tế. E6 đo RSS lấy mẫu của cây tiến trình (có cả khởi động). Kết quả một máy local không chứng minh hiệu năng cụm phân tán. Không trộn benchmark Windows Native với Docker khi so sánh.

## 11. Lỗi thường gặp

| Lỗi / tình huống | Cách xử lý |
| --- | --- |
| `docker is not recognized` | Cài Docker Desktop, mở terminal mới. |
| Không kết nối được Docker Engine | Mở Docker Desktop, chờ engine khởi động và chạy `docker info`. |
| `no configuration file provided` | Mở terminal đúng thư mục chứa `compose.yaml`. |
| Thiếu CSV | Kiểm tra tên và vị trí trong `data/raw/`. |
| `HADOOP_HOME`, `winutils.exe`, `NativeIO$Windows.access0`, PowerShell chặn activate | Các lỗi thường gặp khi chạy Python trực tiếp trên Windows; dùng `docker compose run ...` thay vì chạy native. |
| `JSONDecodeError` ở benchmark | Kiểm tra repo đã có bản vá `jobs/04_benchmark.py` và `jobs/04b_pandas_memory.py` xử lý log xen lẫn JSON; build lại image. |
| Container thiếu RAM / exit code 137 | Kiểm tra RAM Docker/WSL2 và dung lượng host, giảm tải hoặc tăng giới hạn nếu máy đủ RAM. |
| Báo cáo cũ hoặc lỗi ghi file Word | Đóng Word, kiểm tra pipeline hoàn tất và chạy lại bước tạo report nếu cần. |

Compose giới hạn RAM container mặc định 6 GB; Spark mặc định local[2], driver 3g và 16 shuffle partitions. Ví dụ nếu máy đủ RAM và Docker/WSL2 được cấp đủ bộ nhớ, tăng giới hạn container trong phiên PowerShell hiện tại:

```powershell
$env:APP_MEM = "8g"
docker compose run --rm app python run_pipeline.py
```

Lệnh này không tự tăng RAM cấp cho WSL2. Nếu vẫn thiếu bộ nhớ, chạy `--skip-benchmarks` để kiểm tra pipeline chính, rồi đo benchmark riêng khi có đủ tài nguyên.

Sau khi sửa mã nguồn hoặc `requirements.txt`, phải build lại vì Dockerfile sao chép code vào image, không mount toàn bộ mã nguồn:

```powershell
docker compose build
docker compose run --rm app
```

Không cần build lại chỉ vì thay đổi CSV hoặc chạy lại với tham số khác. Không cần xóa volume hoặc dữ liệu để sửa các lỗi thông thường.


