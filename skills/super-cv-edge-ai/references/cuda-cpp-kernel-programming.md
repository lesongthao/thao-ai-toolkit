# Cẩm Nang Lập Trình Nhân Tính Toán GPU CUDA C/C++

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Lập trình nhân tính toán CUDA (CUDA Kernel Programming):** Viết các đoạn mã C/C++ chạy trực tiếp trên hàng ngàn lõi vi xử lý song song của card đồ họa NVIDIA.
- **Ẩn dụ đời sống:** CPU giống như một giáo sư toán học tài ba giải nhanh từng bài toán hóc búa tuần tự; GPU giống như một đội ngũ 10.000 học sinh tiểu học cùng lúc thực hiện các phép cộng trừ đơn giản, giúp hoàn thành bảng tính khổng lồ chỉ trong chớp mắt.
- **Phân cấp luồng tính toán:** Lưới tính toán (Grid) chứa nhiều Khối luồng (Blocks); mỗi Khối luồng chứa tối đa 1024 Luồng (Threads). Các luồng được phần cứng gom thành từng nhóm 32 luồng gọi là Bó luồng (Warp) thực thi đồng nhịp.

## 2. Phân Cấp Bộ Nhớ Trong Kiến Trúc GPU
1. **Bộ nhớ toàn cục (Global Memory):** Dung lượng lớn (ví dụ 16GB VRAM) nhưng độ trễ truy xuất cao (400 - 800 chu kỳ xung nhịp).
2. **Bộ nhớ chia sẻ nội bộ (Shared Memory):** Nằm ngay trên chip SM, tốc độ siêu nhanh tương đương bộ nhớ đệm L1 (độ trễ ~20 chu kỳ xung nhịp). Dùng kỹ thuật Tiling chia nhỏ ma trận để nạp vào Shared Memory.
3. **Thanh ghi phần cứng (Registers):** Nơi chứa biến của từng luồng, nhanh nhất tuyệt đối.

## 3. Mẫu Nhân Ma Trận CUDA C++ Cơ Bản (Tiled Matrix Multiplication)
```cpp
#include <cuda_runtime.h>

#define TILE_WIDTH 16

__global__ void matrixMultiplySharedKernel(const float* A, const float* B, float* C, int N) {
    __shared__ float ds_A[TILE_WIDTH][TILE_WIDTH];
    __shared__ float ds_B[TILE_WIDTH][TILE_WIDTH];

    int bx = blockIdx.x;  int by = blockIdx.y;
    int tx = threadIdx.x; int ty = threadIdx.y;

    int Row = by * TILE_WIDTH + ty;
    int Col = bx * TILE_WIDTH + tx;
    float Pvalue = 0.0f;

    for (int p = 0; p < (N / TILE_WIDTH); ++p) {
        ds_A[ty][tx] = A[Row * N + (p * TILE_WIDTH + tx)];
        ds_B[ty][tx] = B[(p * TILE_WIDTH + ty) * N + Col];
        __syncthreads(); // Đồng bộ toàn bộ các luồng trong khối

        for (int k = 0; k < TILE_WIDTH; ++k) {
            Pvalue += ds_A[ty][k] * ds_B[k][tx];
        }
        __syncthreads();
    }
    if (Row < N && Col < N) {
        C[Row * N + Col] = Pvalue;
    }
}
```

## 4. Tiêu Chuẩn Tối Ưu Hóa Tuyệt Đối
- Luôn tránh phân nhánh điều kiện rẽ nhánh (Warp Divergence) khi các luồng trong cùng 1 warp đi theo các nhánh lệnh `if/else` khác nhau.
- Đảm bảo truy xuất bộ nhớ toàn cục được gộp đồng nhịp (Coalesced Memory Access) dọc theo các ô nhớ liền kề.
