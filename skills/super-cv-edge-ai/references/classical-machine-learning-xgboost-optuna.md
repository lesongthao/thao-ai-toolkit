# Cẩm Nang Học Máy Dữ Liệu Bảng & Tối Ưu Siêu Tham Số (XGBoost & Optuna)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Học máy cổ điển cho dữ liệu bảng (Tabular Machine Learning):** Với các bài toán dữ liệu dạng bảng có cấu trúc (ví dụ: lịch sử cảm biến nhiệt độ, nhật ký xe ra vào bãi đỗ, phân tích lỗi thiết bị), các thuật toán Cây quyết định tăng cường (Gradient Boosted Trees như XGBoost, LightGBM) vượt trội hơn hẳn Deep Learning cả về tốc độ lẫn độ chính xác.
- **Tối ưu hóa siêu tham số kiểu Bayes (Bayesian Optimization with Optuna):** Thay vì mò mẫm thử nghiệm ngẫu nhiên (Random Search) hoặc vét cạn mù quáng (Grid Search), Optuna học từ các lần thử thất bại trước đó để dự đoán vùng không gian siêu tham số nào có xác suất thành công cao nhất.
- **Ẩn dụ đời sống:** Giống như một chuyên gia khoan dầu: thay vì đào bừa khắp cánh đồng, ông ta căn cứ vào kết quả các mũi khoan trước để chọn vị trí tiếp theo có khả năng trúng mỏ dầu lớn nhất.

## 2. Mã Nguồn Huấn Luyện XGBoost Kết Hợp Optuna (Python 3.12)
```python
import optuna
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

def objective(trial: optuna.Trial, X: np.ndarray, y: np.ndarray) -> float:
    """Hàm mục tiêu tìm kiếm siêu tham số tối ưu cho mô hình phân loại XGBoost."""
    params = {
        "verbosity": 0,
        "objective": "binary:logistic",
        "eval_metric": "logloss",
        "n_estimators": trial.suggest_int("n_estimators", 50, 300),
        "max_depth": trial.suggest_int("max_depth", 3, 10),
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        "subsample": trial.suggest_float("subsample", 0.6, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
    }
    
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    model = xgb.XGBClassifier(**params)
    model.fit(X_train, y_train)
    
    preds = model.predict(X_val)
    return float(accuracy_score(y_val, preds))

def run_hyperparameter_tuning(X: np.ndarray, y: np.ndarray, n_trials: int = 50) -> dict[str, any]:
    """Khởi chạy phiên tối ưu hóa siêu tham số bằng Optuna."""
    study = optuna.create_study(direction="maximize")
    study.optimize(lambda trial: objective(trial, X, y), n_trials=n_trials)
    return study.best_params
```

## 3. Tiêu Chuẩn Tiền Xử Lý Dữ Liệu
- Luôn thực hiện phân tầng nhãn (Stratified K-Fold Cross-Validation) khi tập dữ liệu phân loại bị mất cân bằng nhãn.
- Loại bỏ các đặc trưng rò rỉ dữ liệu tương lai (Target Leakage) trước khi huấn luyện mô hình.\n