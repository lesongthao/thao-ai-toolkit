# Nghệ Thuật 3D Thủ Công & GLSL Shader (Không Asset Ngoài)

> Mức kiểm chứng: tổng hợp kinh nghiệm thực chiến Day 12 (Three.js + WebGL2); đối chiếu phiên bản thư viện trước khi áp dụng.

## 1. Luật "Cấm Khối Thô & Màu Phẳng" (*Anti-Primitive Geometry*)
Tránh dựng toàn bộ thế giới bằng `BoxGeometry`/`CylinderGeometry` phủ một màu đặc khiến sản phẩm giống "đồ chơi nhựa":
- **Hình khối hữu cơ (*Organic Geometry*):**
  - Dùng **`LatheGeometry`** cho trang phục xòe bầu bĩnh, nón lá nghiêng góc tự nhiên, thân lồng đèn phình cong hoặc thân sinh vật mềm mại.
  - Dùng **`CatmullRomCurve3` + `TubeGeometry`** cho dải lụa, quái bay uốn lượn, cầu tre cong hoặc dây leo.
  - Dùng **`CapsuleGeometry`** kết hợp tỷ lệ đầu to Chibi (`0.25m`–`0.28m`) để tạo nhân vật đáng yêu, thân thiện.
- **Tạo "Hồn" & Chuyển Động Trễ (*Secondary Motion*):**
  - Gắn đôi mắt có điểm bắt sáng (*Catchlight*) biết chớp theo chu kỳ thời gian, má hồng phát sáng nhẹ.
  - Gắn phụ kiện rung lắc theo tốc độ di chuyển (`sin(walk)`): khăn choàng hai đốt bay, bím tóc lắc, đèn nhỏ treo vành nón đung đưa.

## 2. Vân Bề Mặt Tự Sinh Bằng Canvas 2D (*Procedural Canvas Textures*)
Khi không muốn phụ thuộc tài sản ngoại vi hay tải mạng chậm, dùng HTML5 Canvas 2D vẽ texture lúc khởi tạo (`0 KB` asset ngoài):
- **Mặt địa hình:** Vẽ nền cát ven rìa, thảm cỏ có dải chuyển màu (*RadialGradient*) + hàng nghìn chấm hữu cơ tạo chiều sâu, tự động vẽ đường mòn sỏi mịn nối từ tâm tới tọa độ các mục tiêu chính.
- **Vật liệu tự nhiên:** Tự vẽ vân sớ gỗ (đường ngang ngẫu nhiên), vân đá phiến có đốm rêu xanh.
- **Phân biệt trạng thái cho Trợ năng (*Colorblind-Safe Texture*):** Ví dụ đèn tắt dùng texture giấy rách chữ thập kèm thân xẹp 20%, giúp người chơi mù màu nhận biết ngay lập tức không cần nhìn màu.

## 3. Khí Quyển Nóng – Lạnh, GLSL Shader & Tối Ưu `InstancedMesh`
- **Tương phản Nóng – Lạnh (*Warm vs. Cool Contrast*):** Nền bầu trời, sương đêm, nguy hiểm dùng tông lạnh (chàm `#0E1430`, tím sẫm); nhân vật, đom đóm, ngọn đèn và vùng an toàn dùng tông vàng cam ấm áp (`#F2C14E`, `#FFB347`) kết hợp **`UnrealBloomPass`**.
- **GLSL Shader sống động:**
  - Bầu trời nội suy sắc độ dần theo đồng hồ về cuối màn (Đêm sâu → Rạng đông), kèm sao lấp lánh và trăng khuyết.
  - Thảm cỏ 3D và biển mây dùng **`ShaderMaterial` + `InstancedMesh`**: gom hàng nghìn cụm cỏ thành 1 lượt vẽ (*Draw Call*), đồng thời cho lá cỏ nghiêng theo vector hướng gió thật (`uWindDir`, `uWindStrength`).
- **Tối ưu đường Benchmark (`?bench=1`):** Khi có 200+ thực thể di động để đo hiệu năng, chuyển sang `InstancedMesh` gộp nhóm vật thể thay vì tạo hàng trăm `THREE.Group` + `PointLight` rời rạc giúp giữ khung hình siêu mượt (`> 200 FPS` khi tắt VSync).
