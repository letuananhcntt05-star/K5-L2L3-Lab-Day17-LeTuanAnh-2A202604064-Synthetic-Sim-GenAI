# Ảnh sinh bằng AI

- **Model / công cụ:**
  - Model: **ICBINP – "I Can't Believe It's Not Photography"**, bản tinh chỉnh ảnh chụp chân thực của Stable Diffusion 1.5, giấy phép CreativeML OpenRAIL-M.
  - Nơi chạy: qua **AI Horde** (aihorde.net, mạng GPU cộng đồng, dùng khóa ẩn danh). Ảnh do 4 worker khác nhau sinh.
  - Tham số: 768×448 px (Horde yêu cầu bội số 64), 30 bước, sampler `k_dpmpp_2m` Karras, CFG 7. Seed cố định `20261201 + 100·nhóm + số thứ tự`.
  - Script: [scripts/gen_ai_images.py](../scripts/gen_ai_images.py). Prompt, seed và worker của từng ảnh nằm trong [ai_images/provenance.json](../ai_images/provenance.json), kể cả 8 ảnh đã loại.
  - Lúc đầu mình định chạy SD 1.5 trên GPU máy (RTX 4050). Nhưng mạng quá chậm, chỉ 0,2–1 MB/s, nên tải torch và trọng số (khoảng 5 GB) không xong. Mình thử Pollinations (FLUX) nhưng bị giới hạn lượt miễn phí theo IP, nên chuyển sang AI Horde.
  - Gán nhãn:
    - YOLOv5s (COCO, ONNX) chạy qua OpenCV DNN để gán box sơ bộ ([scripts/prelabel_ai.py](../scripts/prelabel_ai.py)): COCO person → `person`; car, truck → `car`; bus → `bus`; bỏ box nhỏ hơn 20 px.
    - Sau đó mình xem từng ảnh để sửa box (phóng to 1,6 lần, có lưới tọa độ).
    - Cuối cùng xuất `ai_images/boxes.xml` bằng [scripts/export_boxes.py](../scripts/export_boxes.py), đúng định dạng CVAT 1.1 của nút "Tải XML". File đã kiểm tra mở lại được bằng `python scripts/label_ai.py --resume ai_images/boxes.xml`.

- **Prompt (ghi các prompt đã dùng):** mỗi nhóm có 3 biến thể prompt; biến thể 1 có 3 ảnh, biến thể 2 và 3 mỗi biến thể 2 ảnh, tổng 7 ảnh/nhóm. So với prompt gợi ý trong SCENARIO.md, mình đã sửa hai điểm:
  - Đặt vật chính lên đầu prompt và tăng trọng số `( … :1.3)`. Ảnh thử đầu tiên với prompt gốc G2 chỉ ra đường phố mưa, hoàn toàn không có người.
  - Thêm câu phong cách và negative prompt chung.

  | Nhóm | Prompt (phần riêng của nhóm) |
  |---|---|
  | G1 | `(a small child stepping out from behind a parked bus:1.3), Vietnamese residential street, daytime, motorbikes parked on sidewalk` |
  | | `(schoolchild running into the road in front of a stopped city bus:1.3), bus stop in Ho Chi Minh City, cars, afternoon` |
  | | `(little girl with backpack walking out from behind a green bus parked on the right:1.3), Hanoi neighborhood road, shops, overcast` |
  | G2 | `(pedestrian with umbrella crossing the road in front of the car:1.3), Hanoi street at night, heavy rain, wet road reflections, street lights, cars ahead` |
  | | `(person in raincoat walking on zebra crossing:1.3), Vietnamese city street at night, heavy rain, headlights reflecting on wet asphalt, bus in background` |
  | | `(two pedestrians crossing the street:1.3), rainy night in Saigon, shop lights reflecting on wet road, cars parked` |
  | G3 | `(narrow Vietnamese alley with parked cars and people walking:1.2), daytime, tube houses, electric wires overhead` |
  | | `(narrow residential lane, small car parked on the side, people walking:1.2), Hanoi, motorbikes, sunny day` |
  | | `(narrow old quarter street with several pedestrians and a white van parked:1.2), Vietnam, daytime` |
  | G4 | `(bus and cars ahead in dense fog:1.3), Vietnamese road, person walking on roadside, low visibility, morning` |
  | | `(large bus ahead with tail lights in thick morning fog:1.3), rural Vietnamese highway, pedestrian on road shoulder` |
  | | `(pedestrians crossing the road against the sunset, strong backlight, sun glare:1.3), Vietnamese city road, cars and a bus ahead` |
  | G5 | `(crowded city street at rush hour with buses, cars and pedestrians:1.3), Vietnam, evening traffic` |
  | | `(rush hour traffic jam, city bus in the next lane, many cars:1.3), Ho Chi Minh City downtown, pedestrians on sidewalk, motorbikes` |
  | | `(busy intersection at rush hour, people crossing the street, public bus, taxis:1.3), Hanoi, late afternoon` |

  - Phong cách thêm vào mọi prompt: `dashcam photo from car windshield, eye level, street view, photorealistic, natural light, sharp`
  - Negative prompt: `cartoon, illustration, painting, anime, 3d render, deformed, distorted body, extra limbs, melted car, warped wheels, duplicate, blurry, lowres, watermark, text, logo, aerial view`

- **Số ảnh sinh ra:** 35 (7 × 5 nhóm). **Số ảnh giữ lại:** 27 (G1 5 · G2 6 · G3 5 · G4 7 · G5 4). Đã loại 8 ảnh:

  | Ảnh thô | Lý do loại |
  |---|---|
  | `g1_raw03` | Bus và xe con rõ nhưng không có trẻ em, sai kịch bản G1 |
  | `g1_raw04` | Không có trẻ em hay bus; nhìn từ trong cabin, nửa dưới ảnh là taplo |
  | `g2_raw04` | Người mặc áo vằn hòa vào vạch qua đường cũng bị vằn, chân biến dạng |
  | `g3_raw04` | Phố gần như trống, không có ô tô nào |
  | `g3_raw06` | Phố lát đá kiểu châu Âu, sai bối cảnh Việt Nam |
  | `g5_raw02` | Nhìn từ trên cao xuống, mọi vật nhỏ hơn 20 px |
  | `g5_raw05`, `g5_raw06` | Nhìn từ trên cao; đám đông và xe tan thành khối, không tách được từng người |

  **Nhãn trong `boxes.xml`:**
  - Tổng cộng 209 box: 76 `person`, 111 `car`, 22 `bus`. 72 box bật `occluded`; box chạm mép ảnh bật `truncated`.
  - Theo nhóm: G1 26 box (12 bus), G2 47 (32 person), G3 29, G4 32, G5 75.
  - YOLOv5s đưa ra 210 box. Khi rà, mình đã:
    - Xóa 10 box: trùng nhau (cùng một xe bị nhận là cả `car` lẫn `bus`, hoặc car + truck), tài xế nhìn thấy qua kính bus, đốm nhòe ở đáy `g5_02`.
    - Thêm 9 box, chủ yếu người tối trên vỉa hè `g5_01`.
    - Chỉnh lại 13 box. Ví dụ ở `g1_01`, box bus lấn sang cả hàng cây bên trái, đã thu về đúng thân xe.
    - Đổi lớp 2 box: ở `g5_01`, hai xe buýt vàng bị nhận là `car`.
  - Không gán xe máy, xe đạp; người lái xe hai bánh gán `person`.
  - Cố ý không gán, theo quy tắc bỏ vật dưới khoảng 20×20 px và không tách được từng vật:
    - Đám đông trên vỉa hè phải của `g5_04`: người tối, rộng 10–18 px, dính thành khối.
    - Dãy xe đạp và xe máy đỗ trên vỉa hè phải của `g5_03`: người và xe bị model vẽ lẫn vào nhau.
    - Người và xe rất xa ở cuối đường của `g3_02`, `g5_01`, `g5_03`, `g5_04`.
    - Mình đã phóng to 3 lần có lưới tọa độ để kiểm tra trước khi quyết định bỏ qua.
  - Ngoại lệ: một người ở `g5_01` có box rộng 19 px nhưng cao 52 px, tách rõ khỏi nền nên vẫn giữ.

- **Lỗi thường gặp ở ảnh AI:**
  1. **Không theo đúng prompt.**
     - 2/7 ảnh G1 không có trẻ em.
     - Cả 5 ảnh sương mù G4 (g4_01–05) đều có bus nhưng không có người bên lề, dù prompt có ghi.
     - G1 không có ảnh nào đúng ca "bước ra từ sau bus": em bé luôn đã ra hẳn khỏi bus, không bị che, nên không có ca visibility thấp.
  2. **Sai góc camera.** Prompt ghi "dashcam / eye level" nhưng:
     - G5 hầu như luôn nhìn từ tầng 2–3 (g5_01–04), nên phải loại 3 ảnh.
     - G1 đặt camera ngang tầm em bé và ngay sau lưng bé, không giống camera gắn trên xe.
     - g1_04 nhìn từ cửa của một chiếc bus khác.
  3. **Lỗi hình dáng và vật lý.**
     - Đầu bus bị vẽ thành "khuôn mặt" (g1_04, g4_02).
     - Chữ trên bảng tên bus vô nghĩa ("SAMLC", "RNISSC").
     - Hai mặt trời cùng lúc (g4_06).
     - Người nửa trong suốt như bóng ma (người bên trái ở g2_05).
     - Hai người giống hệt nhau như được nhân bản (g2_03).
     - Vạch qua đường biến thành hoa văn (g2_04), màu xanh của "green bus" lan ra cả ảnh (g1_04, g1_05).
  4. **Sai bối cảnh Việt Nam.** Ô tô kiểu cổ châu Âu thập niên 70 (g3_01, g3_02), phố trắng kiểu Âu (g3_05), xe buýt kiểu "school bus" Mỹ (G4). Rất ít xe máy, dù đây là đặc trưng giao thông Việt Nam.
  5. **Mưa không rõ.** G2 có mặt đường ướt và phản chiếu đèn rất đẹp, nhưng gần như không thấy hạt mưa hay vệt mưa, giống lỗi của lô CARLA.

- **So với ảnh CARLA, ảnh AI hơn gì và kém gì:**
  - **Hơn:**
    - Đúng bối cảnh và đa dạng hơn hẳn. Có trẻ em, người cầm ô, áo mưa, nhóm người qua đường, sương dày, ngược sáng, kẹt xe đông.
    - Trong khi đó 30 ảnh CARLA đều cùng một bus trắng nằm ngang, cùng một người áo nâu, cùng màn đêm khô.
    - Mỗi khung có nhiều vật thật sự nhìn thấy được: trung bình 7,7 box/ảnh, so với 2,5 box/ảnh ở CARLA (76 box/30 ảnh).
    - Ánh sáng tự nhiên, mặt đường ướt phản chiếu, nhiều ca che khuất xe–xe và người–người (72 box occluded).
  - **Kém:**
    - **Không có nhãn tự động.** CARLA cho box, mask instance và visibility chính xác đến từng pixel. Ảnh AI phải dùng detector rồi gán tay; khoảng 15% box detector cần xóa, sửa hoặc thêm, và vẫn còn sót người nhỏ trong vùng tối.
    - **Không điều khiển được hình học.** Không đặt được khoảng cách bus 10–12 m, độ cao hay pitch camera, góc bus, hay visibility của người. Không có depth và LiDAR.
    - **Không tái lập chắc chắn.** Cùng seed nhưng chạy trên worker khác có thể ra ảnh khác.
    - **Lỗi hình dáng và vật lý** (mục trên) có thể dạy sai model, nên cần người lọc. Ở lô này đã phải loại 23% (8/35).
    - **Kích thước khác.** Ảnh 768×448, khác lô CARLA 960×540.
  - **Kết luận:**
    - Ảnh AI hợp để bù độ đa dạng về bối cảnh Việt Nam, thời tiết và mật độ.
    - Ca hiếm "người bị bus che một phần" thì cả hai nguồn đều chưa tạo được. Ca này nên sinh bằng CARLA có kịch bản người bước ra từ sau bus (xem đề xuất S-01b trong `carla_review.md`), hoặc dùng img2img/inpainting có ảnh điều khiển.

## Nhận xét từng ảnh giữ lại

| Ảnh | Nội dung và mức độ khớp kịch bản | Lỗi hoặc ghi chú |
|---|---|---|
| g1_01 | Bé gái đi sát hông bus nâu đỗ bên phải, bus vàng và xe con phía xa | Bé đã ra khỏi bus hẳn; camera ngang tầm trẻ |
| g1_02 | Bé đi ngay trước đầu bus, 4 xe con ở xa, 3 xe bị bé hoặc bus che | Đúng ý "trẻ ở cạnh bus", vẫn không bị che |
| g1_03 | Bé áo hồng giữa đường; bus kem phía trước, bus xanh đỗ bên phải; nhà phố kiểu Việt Nam | Ảnh tốt nhất G1: 1 người, 2 bus, 4 xe |
| g1_04 | Bé đeo balo đi giữa hai bus xanh | Đầu bus đối diện như khuôn mặt; camera từ cửa bus |
| g1_05 | Bé đi trên vỉa hè giữa hai bus đỗ | Cả ảnh ám màu xanh lá |
| g2_01 | Người cầm ô qua vạch kẻ ban đêm, xe đỏ bên trái | Rất tối; không thấy hạt mưa |
| g2_02 | Phụ nữ cầm ô bước dài, đường ướt phản chiếu, 8 người mờ phía sau | Người nền mờ, kích thước sát ngưỡng 20 px |
| g2_03 | Hai người cầm ô qua đường, xe trắng đỗ trái, người cầm ô trên vỉa hè | Hai người chính giống hệt nhau |
| g2_04 | Người mặc áo mưa đen, ô vằn, nhiều người nền | Vạch qua đường biến dạng thành hoa văn |
| g2_05 | Ba người cầm ô băng ngang trước 3 xe bật đèn | Người bên trái nửa trong suốt; xe phải bị người che |
| g2_06 | Hai người nắm tay đi qua đường đêm mưa, xe xa | Vật nhỏ, rất tối, hợp làm hard example |
| g3_01 | Phố cũ hẹp, 5 xe đỗ hai bên, 2 người đứng lề, dây điện | Xe kiểu cổ châu Âu |
| g3_02 | Phố hẹp, 4 xe đỗ | Người chỉ còn rất nhỏ ở xa (dưới 20 px) |
| g3_03 | Ngõ hẹp, 6 người đi bộ trên vỉa hè, 4 xe đỗ | Khớp G3 nhất |
| g3_04 | Phố có người đi xe máy, người đi bộ | Không có ô tô; đường rộng, không phải ngõ |
| g3_05 | Phố trắng, người đi xe đạp và người đi bộ | Kiểu châu Âu; vật nhỏ |
| g4_01 | Sương dày, bus đi tới bật đèn | Không có người bên lề; chữ trên bus vô nghĩa |
| g4_02 | Bus trên khúc cua sương | Đầu bus như khuôn mặt |
| g4_03 | Bus nhỏ ở xa, gần như chìm trong sương | Ca khó tốt (bus khoảng 88×83 px) |
| g4_04 | Bus giữa đường sương, vệt đèn đỏ trên mặt đường | Bus chạy giữa vạch vàng |
| g4_05 | Bus rất gần, đèn tín hiệu đỏ phía sau | Không có người |
| g4_06 | Ngược sáng hoàng hôn, 5 người qua vạch, 7 xe | Hai mặt trời |
| g4_07 | Ngược sáng, hai người đi dọc mép đường, 13 xe đỗ, che lẫn nhau | Bóng đổ hợp lý; ảnh tốt nhất G4 |
| g5_01 | Phố đông chiều tối, 5 bus, 6 xe, 6 người trên vỉa hè | Nhìn từ trên cao; người tối, nhỏ |
| g5_02 | Tan tầm, 11 xe, đông người hai bên (7 người đủ cỡ để gán) | Đốm nhòe ở đáy ảnh (không gán nhãn) |
| g5_03 | Kẹt xe dài dưới cầu vượt, 17 xe, xe máy bên phải | Nhìn từ cao; nhiều xe xa dưới 20 px bị bỏ qua |
| g5_04 | Kẹt xe dưới cầu vượt, 20 xe che nhau | Nhìn từ cao; không có bus |

Ảnh sinh bằng ICBINP (Stable Diffusion 1.5 fine-tune) qua AI Horde, dùng theo giấy phép CreativeML OpenRAIL-M cho mục đích học tập.
