# Cẩm Nang Xử Lý Tín Hiệu Âm Thanh & Rung Động (Audio DSP & NVH)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Biến đổi Fourier nhanh (Fast Fourier Transform - FFT):** Thuật toán toán học kỳ diệu giúp phân tách một tín hiệu âm thanh hoặc rung lắc hỗn loạn theo thời gian thành các thành phần tần số đơn lẻ cấu thành nên nó.
- **Ẩn dụ đời sống:** Giống như một chiếc lăng kính khúc xạ: ánh sáng mặt trời chiếu vào lăng kính bị bẻ cong và tách ra thành 7 sắc cầu vồng riêng biệt (Đỏ, Cam, Vàng, Lục, Lam, Chàm, Tím); FFT cũng tách một âm thanh phức tạp thành các nốt nhạc tần số cao thấp khác nhau.
- **Kỹ thuật phân tích tiếng ồn và rung động ô tô (NVH - Noise, Vibration, Harshness):** Đo đạc chấn động của động cơ điện và khung gầm xe để phát hiện sớm các hiện tượng mòn ổ bi, lỏng ốc vít hoặc lệch trục cơ khí trước khi xảy ra sự cố gãy vỡ.

## 2. Quy Trình Chuyển Đổi Sang Biểu Đồ Phổ Mel (Mel-Spectrogram)
```text
[Tín hiệu Micro / Cảm biến gia tốc IMU thô]
                      │
                      ▼
[Cắt khung ngắn có đệm chồng lấp (Windowing: Hanning)]
                      │
                      ▼
[Biến đổi Fourier thời gian ngắn (STFT)]
                      │
                      ▼
[Lọc theo thang cảm nhận thính giác người (Mel Scale Filterbank)]
                      │
                      ▼
[Ảnh phổ Mel-Spectrogram nạp vào mạng nơ-ron nhận diện giọng nói / lỗi]
```

## 3. Mẫu Code Phân Tích Tần Số FFT Bằng NumPy / SciPy
```python
import numpy as np
from scipy.fft import rfft, rfftfreq

def analyze_vibration_frequencies(sensor_signal: np.ndarray, sample_rate_hz: int = 4000) -> tuple[float, float]:
    """
    Phân tích đỉnh tần số rung động động cơ xe từ cảm biến gia tốc piezo.
    
    Args:
        sensor_signal: Mảng tín hiệu dao động biên độ theo thời gian (1D).
        sample_rate_hz: Tần số lấy mẫu cảm biến (Hz).
    Returns:
        Bộ tuple gồm: (Tần số rung lắc mạnh nhất Hz, Biên độ đỉnh tương ứng).
    """
    n_samples = len(sensor_signal)
    # Áp dụng cửa sổ Hanning để triệt tiêu hiện tượng rò rỉ phổ (Spectral Leakage)
    windowed_signal = sensor_signal * np.hanning(n_samples)
    
    # Thực thi biến đổi FFT thực
    yf = rfft(windowed_signal)
    xf = rfftfreq(n_samples, 1.0 / sample_rate_hz)
    
    magnitudes = np.abs(yf)
    peak_index = np.argmax(magnitudes[1:]) + 1 # Bỏ qua thành phần một chiều DC
    
    dominant_frequency = float(xf[peak_index])
    peak_magnitude = float(magnitudes[peak_index])
    
    return dominant_frequency, peak_magnitude
```

## 4. Tiêu Chuẩn Ứng Dụng Trong Chẩn Đoán Lỗi Xe
- Tần số rung lắc của ổ bi hỏng thường xuất hiện ở dải cao tần ($2 	ext{ kHz} - 5 	ext{ kHz}$), trong khi hiện tượng lệch trục động cơ xuất hiện ở tần số cơ bản ($1X$ tốc độ quay trục).
- Tích hợp thuật toán phát hiện giọng nói (Voice Activity Detection - VAD) để lọc bỏ tạp âm gió rít khi xe chạy ở vận tốc cao trên cao tốc.\n
