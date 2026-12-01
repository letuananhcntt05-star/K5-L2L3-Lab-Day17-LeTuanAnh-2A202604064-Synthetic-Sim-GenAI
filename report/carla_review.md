# Report review lô ảnh CARLA

Kịch bản của lô: xem [SCENARIO.md](../SCENARIO.md). Mỗi ảnh điền 3 dòng; ảnh thứ hai vẽ [nhãn mô phỏng](../labels_carla/README.md). Cuối file viết tổng kết cho cả lô.

> **Cách đọc số liệu trong report**
> - Khoảng cách tới bus ước lượng từ bề rộng box: camera 960 px, FOV 90° nên tiêu cự f = 480 px; bus Fuso Rosa trong CARLA dài 10,27 m, rộng 3,94 m. Tâm bus ≈ 480·10,27 / rộng_box + 1,97 m. Đối chiếu với một frame có tọa độ 3D trong `kitti/meta` (box 542 px ↔ 10,9 m) thì sai số khoảng ±0,5 m.
> - Khoảng cách tới người: ≈ 480·1,8 m / chiều cao box.
> - "Độ sáng" là giá trị xám trung bình của ảnh (0–255).
> - "null" là object có `bbox_xywh = null`, tức bị che hoàn toàn hoặc nằm ngoài khung.
> - Mình đã đối chiếu `objects.json` với `instance/`: bbox trùng đúng biên mask, số pixel khớp `visible_pixels`, không có instance nào trong mask mà thiếu nhãn.
> - Quy tắc lọc đề xuất cho tập huấn luyện:
>   - Bỏ object null.
>   - Bỏ box có cạnh < 20 px.
>   - Bỏ `car` có visibility < 0,25.
>   - Gắn `occluded` khi visibility < 0,9, gắn `truncated` khi box chạm mép ảnh.

## 01. 0043cbf5.png

![0043cbf5.png](../data/class_pack/road/qc/rgb/0043cbf5.png)

![nhãn 0043cbf5.png](../labels_carla/overlay/0043cbf5.png)

- Hiện trạng: Đêm, trời xám đen, đèn đường bật, có sương mỏng. Không thấy hạt mưa, mặt đường chỉ hơi ẩm. Bus trắng sọc xanh chữ "CARLA" nằm vuông góc chắn cả hai làn, cách ≈10,5 m (đạt yêu cầu 10–12 m). Người áo nâu đi ngang phía trước, cách ≈6,8 m, thấy trọn người. Bên trái là khối nhà đỏ nhiều tầng, bên phải là nhà hai tầng. Ngoài ra không còn xe hay người nào trong khung. So với S-01: đúng phần bus và người, sai phần mưa và mật độ.
- Nhận xét nhãn: Box bus #1 (vis 0,99) và person #3 (vis 1,00) sát mask. Box bus dài thêm khoảng 25 px bên phải vì tính cả gương chiếu hậu, vẫn chấp nhận được. 14 object còn lại (11 car, 3 person) là null, cần loại khỏi file huấn luyện. Không thấy vật nào thiếu nhãn.
- Cần cải thiện kịch bản: `weather.rain` 42 không tạo ra mưa nhìn thấy được. Tăng `precipitation` lên 80, thêm `precipitation_deposits` 60 và `wetness` 70 để có vũng nước và vệt phản chiếu. Spawn 2–3 xe ở làn đối diện trong khoảng 15–30 m để mật độ thể hiện được trong khung.

## 02. 097fbf54.png

![097fbf54.png](../data/class_pack/road/qc/rgb/097fbf54.png)

![nhãn 097fbf54.png](../labels_carla/overlay/097fbf54.png)

- Hiện trạng: Đêm, có đèn đường phía sau, mặt đường có vệt phản chiếu ướt nhưng không có hạt mưa. Đầu bus dí sát vào tường kè đá bên phải, trông như xe đâm vào tường (không thật). Tán cây thông đè lên góc trái nóc bus; gốc cây phía sau lộ ra qua khe gầm xe. Bus ≈9,4 m, gần hơn yêu cầu một chút. Người đứng sát bánh trước, ≈6,0 m. Dữ liệu có 29 car và 10 person nhưng không ai lọt vào khung.
- Nhận xét nhãn: Mask bus đã trừ phần tán cây che (vis 0,94) là đúng. Box vẫn bao cả vùng lá vì box tính theo điểm ngoài cùng của phần nhìn thấy, chấp nhận được. Box person #3 sát. 39 object null cần loại. Không thiếu nhãn.
- Cần cải thiện kịch bản: Dời điểm đặt bus cách tường ít nhất 2 m và kiểm tra va chạm giữa bounding box của bus với vật tĩnh trước khi ghi frame. Đoạn đường có tường kè đá bên phải này lặp lại ở 6/30 ảnh (02, 04, 13, 14, 15, 30); nên giới hạn tối đa 2 frame cho một vị trí.

## 03. 1351ff43.png

![1351ff43.png](../data/class_pack/road/qc/rgb/1351ff43.png)

![nhãn 1351ff43.png](../labels_carla/overlay/1351ff43.png)

- Hiện trạng: Ngã tư có đèn tín hiệu đang đỏ và hai cột đèn đường. Sương nhẹ làm phần nền phía xa bị nhạt. Mặt đường khô, không có mưa. Bus ≈10,6 m chắn giữa ngã tư. Người ≈7,2 m đi qua giữa thân bus. Cảnh rất vắng: frame này chỉ có 7 actor (1 person, 5 car bị che hoàn toàn). Đạt yêu cầu khoảng cách, thiếu mưa và mật độ.
- Nhận xét nhãn: Hai box bus và person sát mask. 5 car null cần loại. Không thiếu nhãn. Ảnh sạch, có thể dùng làm mẫu "dễ".
- Cần cải thiện kịch bản: Tăng `density.walkers` lên đủ 20 và ưu tiên spawn quanh vạch qua đường của ngã tư. Thêm 2–3 xe dừng chờ đèn đỏ ở nhánh đường vuông góc để có xe con trong khung.

## 04. 1ec8b76a.png

![1ec8b76a.png](../data/class_pack/road/qc/rgb/1ec8b76a.png)

![nhãn 1ec8b76a.png](../labels_carla/overlay/1ec8b76a.png)

- Hiện trạng: Đêm. Thân cây thông lớn đứng trước bên trái, tán cây che góc trái nóc bus. Tường kè bên phải được đèn chiếu sáng. Một xe thể thao màu đỏ (car #16) đang chạy ở làn phải và bật đèn pha. Người đứng ở mép trái, cạnh bánh sau, sát vỉa hè. Bus ≈11,2 m. Mặt đường ẩm có phản chiếu nhẹ nhưng không thấy mưa rơi.
- Nhận xét nhãn: Box car #16 (129×39, vis 1,00) sát xe, nên giữ. Box person #3 (44×123) sát; chữ của overlay đè lên đầu người nhưng không ảnh hưởng nhãn. Box bus (vis 0,93) bao luôn phần tán cây phía trước. 34 object null cần loại. Nhãn đủ.
- Cần cải thiện kịch bản: Đây là một trong số ít frame có xe khác thấy rõ, nên giữ. Tuy vậy người đang đứng chờ ở đuôi xe, chưa phải ca "bước ra từ sau bus". Cần thêm frame người ló nửa thân ra khỏi mép bus (visibility 0,3–0,7).

## 05. 2b359456.png

![2b359456.png](../data/class_pack/road/qc/rgb/2b359456.png)

![nhãn 2b359456.png](../labels_carla/overlay/2b359456.png)

- Hiện trạng: Bus rất gần (box 713 px, ≈8,9 m, dưới mức 10 m yêu cầu). Mũi xe chồm lên quảng trường lát gạch có chậu hoa bên phải, bánh trước leo lên mép vỉa hè nên thân xe nghiêng; cách đặt xe này không hợp lý. Người ≈5,5 m đi giữa đường. Đêm, có sương, đường khô, không mưa. Nền là dãy chung cư cao tầng.
- Nhận xét nhãn: Car #4 chỉ là một dải 77×5 px lộ ra dưới gầm bus, vis 0,01 (55 px), phải lọc. Box bus và person sát. 9 null cần loại.
- Cần cải thiện kịch bản: Chỉ cho phép đặt bus trên waypoint của làn xe (không cho bánh lên sidewalk). Đặt khoảng cách tối thiểu tới tâm bus là 10 m.

## 06. 316d1bd3.png

![316d1bd3.png](../data/class_pack/road/qc/rgb/316d1bd3.png)

![nhãn 316d1bd3.png](../labels_carla/overlay/316d1bd3.png)

- Hiện trạng: Ngã ba khu dân cư: nhà mái đỏ bên phải, tường bê tông và một cột đèn bên trái. Ảnh tối (độ sáng 73), trời đen như nửa đêm chứ không giống chập tối (mặt trời −8°). Mặt đường khô, không mưa. Bus ≈9,8 m, người ≈6,3 m đi trước đầu bus. Không có xe khác.
- Nhận xét nhãn: Hai box sát. 10 null (8 car, 2 person) cần loại. Không thiếu nhãn.
- Cần cải thiện kịch bản: Kiểm tra lại `sun_altitude_angle`: ở −8° trời phải còn ánh xanh chạng vạng, ở đây trông như −30°. Thêm xe đỗ ở nhánh đường bên phải.

## 07. 3c3a5540.png

![3c3a5540.png](../data/class_pack/road/qc/rgb/3c3a5540.png)

![nhãn 3c3a5540.png](../labels_carla/overlay/3c3a5540.png)

- Hiện trạng: Đêm. Tòa nhà gạch đỏ bên phải, cột đèn tín hiệu bên trái. Một xe xanh (car #12) đứng ở làn trái phía sau. Có vệt đèn hậu đỏ phản chiếu trên mặt đường dưới chân người, cho thấy có xe đang khuất sau bus. Bus ≈10,9 m, người ≈7,3 m, đúng vị trí kịch bản. Đường hơi ướt nhưng không mưa.
- Nhận xét nhãn: Car #12 (207×71, vis 0,94) cần giữ. Car #7 (82×18, vis 0,18) chỉ là phần gầm xe thấy qua khe dưới bus, nên lọc (cao dưới 20 px, visibility thấp). Box bus và person sát. 10 null.
- Cần cải thiện kịch bản: Bố cục tốt. Chỉ cần mưa thật và nước đọng trên đường để vệt đèn hậu phản chiếu rõ hơn.

## 08. 40394169.png

![40394169.png](../data/class_pack/road/qc/rgb/40394169.png)

![nhãn 40394169.png](../labels_carla/overlay/40394169.png)

- Hiện trạng: Ảnh chụp trong đường hầm hoặc garage ngầm: tường gạch men trắng, trụ bê tông, đèn trần chói. Điều này sai với kịch bản "đêm mưa ngoài phố" vì trong hầm không thể có mưa. Nửa trên ảnh sáng nhất lô (106) do đèn trần. Sàn có vũng nước loang. Bus ≈10,1 m, đuôi sát trụ bê tông. Người đứng ở đuôi bus.
- Nhận xét nhãn: Car #2 (38×9, vis 0,03) nằm dưới gầm bus, phải lọc. Box bus và person sát. 18 null.
- Cần cải thiện kịch bản: Loại ảnh này khỏi lô S-01. Khi sinh lại, loại các spawn point có mái che (raycast lên trời trúng vật thể) để không đặt cảnh trong hầm.

## 09. 4cdef839.png

![4cdef839.png](../data/class_pack/road/qc/rgb/4cdef839.png)

![nhãn 4cdef839.png](../labels_carla/overlay/4cdef839.png)

- Hiện trạng: Phố có dãy nhà trắng gắn nhiều cục nóng điều hòa bên phải, cột đèn đường phía trên. Đêm, mặt đường khô có phản chiếu nhẹ, không mưa. Bus ≈10,0 m, người ≈6,5 m đi qua trước đầu bus. Nền đơn giản, không có xe khác.
- Nhận xét nhãn: Box bus 614×275 (vis 0,988) và box person 43×133 sát mask từ đầu tới gót. Phần bus bị trừ khỏi mask đúng bằng chỗ người đứng che trước thân xe, nên hai box chồng nhau nhưng mask vẫn tách đúng. 6 null (4 person, 2 car) nằm sau bus hoặc ngoài khung, cần loại. Không có xe hay người nào nhìn thấy mà thiếu nhãn; cục nóng điều hòa và nhà không thuộc 3 lớp.
- Cần cải thiện kịch bản: Đây là khu nhà dân nên thêm xe đỗ dọc lề phải và 2–3 người đứng trên vỉa hè; hiện 4 người trong dữ liệu đều nằm ngoài khung.

## 10. 506e3c94.png

![506e3c94.png](../data/class_pack/road/qc/rgb/506e3c94.png)

![nhãn 506e3c94.png](../labels_carla/overlay/506e3c94.png)

- Hiện trạng: Đoạn đường cong ở khu ngoại ô có bãi cỏ, cây và nhà gỗ. Bus ≈10,1 m đặt ngay khúc cua, đầu xe lấn sát mép cỏ. Người ≈6,7 m đi ngang ở phần đuôi bus. Mặt đường có mảng ẩm nhưng không có mưa. Frame chỉ có 5 actor.
- Nhận xét nhãn: Box bus 604×255 (vis 0,98) bao cả gương chiếu hậu bên phải. Box person 45×129 sát; người đứng trước đuôi bus che một phần bánh sau, và mask bus đã trừ đúng vùng đó. 3 null (2 person, 1 car) cần loại. Nhà gỗ, cây, bãi cỏ không thuộc 3 lớp; không thiếu nhãn.
- Cần cải thiện kịch bản: Không đặt bus ở khúc cua (bus nằm ngang trên đường cong rất khó hiểu). Chọn đoạn đường thẳng có vạch qua đường hoặc trạm dừng xe buýt.

## 11. 5b7d2bfe.png

![5b7d2bfe.png](../data/class_pack/road/qc/rgb/5b7d2bfe.png)

![nhãn 5b7d2bfe.png](../labels_carla/overlay/5b7d2bfe.png)

- Hiện trạng: Đường hai làn, bên phải có tường gạch, bãi cỏ và cây lá đỏ kiểu mùa thu, bên trái có đèn đường. Bánh trước bus chạm mép cỏ. Người ≈7,5 m đi trước đầu xe. Frame này chỉ có 3 actor (bus, người, 1 car bị che), quá vắng so với yêu cầu 40 xe và 20 người.
- Nhận xét nhãn: Box bus 544×239 (vis 0,989) và box person 38×115 sát mask. Người ở đây nhỏ nhất trong các frame chỉ có hai vật (2112 px) nhưng vẫn trên ngưỡng 20 px, nên giữ. Chỉ có 1 car null cần loại; cột đèn và cây lá đỏ không cần nhãn. Nhãn không thiếu, nhưng ảnh chỉ có 2 box nên ít giá trị huấn luyện.
- Cần cải thiện kịch bản: Ghi log số actor thực sự spawn được mỗi frame. Nếu Traffic Manager thiếu spawn point thì spawn trong bán kính 60 m quanh xe ego thay vì rải khắp bản đồ.

## 12. 6274601d.png

![6274601d.png](../data/class_pack/road/qc/rgb/6274601d.png)

![nhãn 6274601d.png](../labels_carla/overlay/6274601d.png)

- Hiện trạng: Khu chung cư nhiều tầng có ban công bên phải, đêm, sương nhẹ. Bus rất gần (≈9,2 m), chiếm 680/960 px chiều ngang. Người ≈5,9 m đứng ngay trước bánh sau, chân trùng với bánh xe. Dữ liệu có 13 person và 21 car nhưng tất cả đều bị bus che hoặc ngoài khung.
- Nhận xét nhãn: Box bus 680×302 (vis 0,98) và box person 52×146 sát mask. Chân người trùng bánh sau, nhưng mask vẫn tách đúng: bánh xe bị trừ khỏi bus ở chỗ người đứng che. 34 null (13 person, 21 car) cần loại; đây là frame có nhiều object vô hình nhất sau ảnh 02, 15 và 28. Không thiếu nhãn.
- Cần cải thiện kịch bản: Nhiều người đang đứng khuất sau bus. Nên chụp thêm frame sau 0,5–1 s để vài người ló ra khỏi mép bus (visibility 0,2–0,6), tức đúng ca hiếm mà kịch bản nhắm tới.

## 13. 659549ba.png

![659549ba.png](../data/class_pack/road/qc/rgb/659549ba.png)

![nhãn 659549ba.png](../labels_carla/overlay/659549ba.png)

- Hiện trạng: Lại là đoạn tường kè đá bên phải (giống ảnh 02, 15, 30). Đèn pha của một xe khuất sau bus rọi thành vệt sáng tròn trên tường. Bên trái là dãy nhà và cột đèn đường. Mặt đường ướt có phản chiếu. Bus ≈11,2 m, người ≈7,6 m trước đầu bus.
- Nhận xét nhãn: Car #2 (80×6, vis 0,03) phải lọc. Car #17 (23×29, vis 0,27) là xe xa bên lề trái bị bus che phần lớn, kích thước sát ngưỡng 20 px: giữ và bật occluded, hoặc lọc nếu dùng ngưỡng visibility 0,3. 24 null.
- Cần cải thiện kịch bản: Vệt đèn trên tường cho thấy có xe ngay sau bus. Đổi thời điểm chụp để xe đó ló đầu ra khỏi đuôi bus, tạo ca "xe bị che một phần".

## 14. 6b3f55f3.png

![6b3f55f3.png](../data/class_pack/road/qc/rgb/6b3f55f3.png)

![nhãn 6b3f55f3.png](../labels_carla/overlay/6b3f55f3.png)

- Hiện trạng: Đêm, cột đèn đường bên trái, tường kè được chiếu sáng bên phải. Một xe đỏ (car #14) chạy ở làn phải và bị cắt ở mép phải ảnh. Người ≈6,2 m đi qua giữa thân bus. Bus ≈10,0 m. Đường khô, không mưa.
- Nhận xét nhãn: Box car #14 (181×59, vis 0,97) chạm mép phải (x + w = 960), cần thêm cờ truncated, vì visibility chỉ tính phần trong khung nên vẫn gần 1. Box bus và person sát. 30 null.
- Cần cải thiện kịch bản: Có xe đối diện là tốt. Nên đa dạng hóa người đi bộ: frame này vẫn là cùng mẫu người áo nâu như 29 ảnh khác.

## 15. 72f550e0.png

![72f550e0.png](../data/class_pack/road/qc/rgb/72f550e0.png)

![nhãn 72f550e0.png](../labels_carla/overlay/72f550e0.png)

- Hiện trạng: Cùng đoạn tường kè đá với ảnh 02, 13, 30. Đêm, đường ướt có phản chiếu. Bus ≈10,7 m. Người đứng sát đầu bus, gần tường (≈7,1 m). Bánh sau bus có một mảng bóng đen vuông ở chân, trông như bánh lún xuống mặt đường (lỗi bóng hoặc vật lý). Frame chứa 30 car và 11 person, nhưng không ai thấy được.
- Nhận xét nhãn: Hai box sát. 41 null, nhiều nhất lô; file nhãn phình to vì object vô hình. Không thiếu nhãn.
- Cần cải thiện kịch bản: Chỉ giữ 1–2 frame ở vị trí này. Lấy mẫu bus và người ở nhiều đoạn đường khác nhau của Town03 (khu trung tâm, vòng xuyến, đường lớn).

## 16. 8a6f0943.png

![8a6f0943.png](../data/class_pack/road/qc/rgb/8a6f0943.png)

![nhãn 8a6f0943.png](../labels_carla/overlay/8a6f0943.png)

- Hiện trạng: Đêm. Nhà gạch bên trái; bên phải là bãi cỏ có ghế đá và thùng rác. Có thêm người thứ hai (person #7, nữ, áo xanh) đứng trên vỉa hè cạnh đầu bus; đây là một trong hai frame duy nhất có người thứ hai thấy rõ. Bus ≈9,8 m, người chính ≈6,0 m đi trước bánh trước. Đường hơi ướt.
- Nhận xét nhãn: Box person #7 (53×187, vis 1,00) sát, cần giữ. Box bus và person #3 sát. 4 null. Không thiếu nhãn (ghế, thùng rác không thuộc 3 lớp).
- Cần cải thiện kịch bản: Nên nhân rộng kiểu frame này: nhiều người khác nhau (giới tính, tuổi, quần áo, có ô) đứng chờ quanh trạm bus.

## 17. 8ebd5b5d.png

![8ebd5b5d.png](../data/class_pack/road/qc/rgb/8ebd5b5d.png)

![nhãn 8ebd5b5d.png](../labels_carla/overlay/8ebd5b5d.png)

- Hiện trạng: Tường gạch và cây bên phải, sương làm nền phía xa mờ. Bus ≈9,5 m (656 px). Người ≈5,8 m đi trước đuôi bus. Frame chỉ có 3 actor. Đường khô, không mưa. Không thấy "xe con phía trước" mà S-01 yêu cầu.
- Nhận xét nhãn: Box bus 656×298 (vis 0,984) chiếm khoảng 38% diện tích ảnh. Box person 53×148 sát; người đứng trước đuôi bus nên mask bus bị trừ đúng phần thân và chân người. 1 car null cần loại. Không thiếu nhãn; nên giữ ảnh vì người lớn và rõ.
- Cần cải thiện kịch bản: Spawn một xe con trong làn của ego, cách 6–8 m (nằm giữa ego và bus), để có ca bus và xe con cùng che người. Trong cả 30 ảnh chưa thấy chiếc xe dẫn đầu này.

## 18. 96ed17c4.png

![96ed17c4.png](../data/class_pack/road/qc/rgb/96ed17c4.png)

![nhãn 96ed17c4.png](../labels_carla/overlay/96ed17c4.png)

- Hiện trạng: Bus gần nhất lô (726 px, ≈8,8 m), không đạt yêu cầu 10–12 m. Bên phải có hàng rào gỗ và bụi cây, trên mặt đường có mũi tên quay đầu. Người ≈5,3 m đi trước đầu bus. Đường khô, có đèn đường, không mưa.
- Nhận xét nhãn: Hai box sát. Box bus 726×292 chiếm gần 41% diện tích ảnh. 26 null. Không thiếu nhãn.
- Cần cải thiện kịch bản: Lấy mẫu khoảng cách bus đều trong 10–14 m và kiểm tra lại sau khi spawn, vì bus có vẻ bị Traffic Manager kéo lại gần.

## 19. 9aa52ae6.png

![9aa52ae6.png](../data/class_pack/road/qc/rgb/9aa52ae6.png)

![nhãn 9aa52ae6.png](../labels_carla/overlay/9aa52ae6.png)

- Hiện trạng: Ngã tư có đèn đỏ ở hai phía, dãy nhà gạch kiểu cũ có cửa sổ sáng đèn. Bus nằm giữa ngã tư (≈10,4 m). Người ≈6,9 m đi qua giữa thân bus, nhìn nghiêng nên dáng rất hẹp. Mặt đường có vệt ướt, không có mưa.
- Nhận xét nhãn: Box person 27×126 hẹp vì người đang nghiêng nhưng sát mask. Box bus sát. 4 null. Không thiếu nhãn.
- Cần cải thiện kịch bản: Bus dừng ngang giữa ngã tư khi đèn đỏ là không thực tế. Nên đặt bus ở trạm dừng hoặc lề đường ngay trước vạch qua đường.

## 20. a126bc19.png

![a126bc19.png](../data/class_pack/road/qc/rgb/a126bc19.png)

![nhãn a126bc19.png](../labels_carla/overlay/a126bc19.png)

- Hiện trạng: Dưới cầu đường sắt trên cao, bên phải là nhà tường gạch đỏ. Đầu bus chạm vào trụ bê tông của cầu (lỗi va chạm/xuyên vật thể). Người ≈6,8 m đi trước đầu bus. Đường khô có mảng ướt, ánh sáng vàng từ đèn dưới gầm cầu.
- Nhận xét nhãn: Hai box sát. Trụ nằm sau bus nên không làm giảm visibility (0,99). 14 null. Không thiếu nhãn.
- Cần cải thiện kịch bản: Kiểm tra bounding box của bus với static mesh (trụ, tường) và loại spawn nào chồng lấn. Vị trí "dưới cầu cạn" đã xuất hiện ở 4 ảnh (20, 21, 23, 26).

## 21. a3cc7d29.png

![a3cc7d29.png](../data/class_pack/road/qc/rgb/a3cc7d29.png)

![nhãn a3cc7d29.png](../labels_carla/overlay/a3cc7d29.png)

- Hiện trạng: Đêm, phía sau có cầu cạn và nhà. Bên trái, một xe xanh bật đèn pha (car #4) bị bus che một phần. Mặt đường ướt rõ nhất lô với nhiều vệt phản chiếu, gần với không khí "đêm mưa" của S-01 nhất, nhưng vẫn không có hạt mưa. Bus ≈9,1 m. Người ≈5,6 m đi trước bánh sau.
- Nhận xét nhãn: Car #4 (129×77, vis 0,58) cần giữ và bật occluded. Car #2 có box 6×2 với vis 0,00 (chỉ 9 px), vô nghĩa, phải lọc. Box bus và person sát. 1 null.
- Cần cải thiện kịch bản: Là frame mẫu tốt về che khuất xe. Chỉ cần bật hạt mưa và giọt nước trên kính camera.

## 22. aa16401a.png

![aa16401a.png](../data/class_pack/road/qc/rgb/aa16401a.png)

![nhãn aa16401a.png](../labels_carla/overlay/aa16401a.png)

- Hiện trạng: Lại ở trong hầm (tường gạch men, đèn ống huỳnh quang). Đuôi bus cắm vào bức tường bê tông bên trái, khiến bus chỉ còn vis 0,86. Người ≈6,3 m đứng ở đầu bus. Không có mưa, ánh sáng hoàn toàn nhân tạo. Sai bối cảnh S-01.
- Nhận xét nhãn: Mask bus đúng (đã trừ phần nằm trong tường), box bắt đầu từ mép tường. Box person sát. 19 null.
- Cần cải thiện kịch bản: Loại ảnh khỏi lô. Lọc bỏ các spawn point trong hầm của Town03 (3/30 ảnh nằm trong hầm: 08, 22, 24).

## 23. b5167bd2.png

![b5167bd2.png](../data/class_pack/road/qc/rgb/b5167bd2.png)

![nhãn b5167bd2.png](../labels_carla/overlay/b5167bd2.png)

- Hiện trạng: Dưới cầu đường sắt trên cao. Bên trái có ghế đá và bụi cây, bên phải là cửa kính cửa hàng. Ảnh sáng nhất lô (độ sáng 114) nhờ đèn dưới gầm cầu. Mặt đường bóng ướt. Bus ≈9,2 m, người ≈5,6 m đi qua giữa thân bus. Frame chỉ có 3 actor.
- Nhận xét nhãn: Box bus 683×282 (vis 0,984) và box person 49×153 sát. Ánh đèn dưới gầm cầu chiếu đều nên mép mask không bị nhòe, kể cả ở bánh xe. 1 car null cần loại. Ghế đá, bụi cây, cửa kính không thuộc 3 lớp; không thiếu nhãn.
- Cần cải thiện kịch bản: Bối cảnh có mái che nên dù bật mưa cũng không có mưa rơi trước camera. Chuyển bus ra đoạn đường không có cầu, và tăng mật độ (frame này gần như trống).

## 24. ba18d40f.png

![ba18d40f.png](../data/class_pack/road/qc/rgb/ba18d40f.png)

![nhãn ba18d40f.png](../labels_carla/overlay/ba18d40f.png)

- Hiện trạng: Garage ngầm. Trụ bê tông xuyên qua giữa thân bus, chia bus làm hai (vis 0,66), và bánh trước lơ lửng trên mặt đất. Đây là lỗi vật lý nặng nhất lô. Người mặc đồ tối đứng trước trụ, gần như hòa vào nền tối (độ sáng 51). Không mưa.
- Nhận xét nhãn: Bus có một box 628×274 bao qua cả trụ, đúng quy tắc "mỗi vật một box" nhưng khoảng 1/3 box là trụ bê tông. Person vis 1,00 nhưng tương phản rất thấp; nếu giữ ảnh thì đây là hard example.
- Cần cải thiện kịch bản: Loại ảnh khỏi lô. Thêm bước kiểm tra chồng lấn giữa bus và vật tĩnh (overlap > 0 thì spawn lại) và loại vị trí trong hầm.

## 25. cac46a37.png

![cac46a37.png](../data/class_pack/road/qc/rgb/cac46a37.png)

![nhãn cac46a37.png](../labels_carla/overlay/cac46a37.png)

- Hiện trạng: Ảnh tối (độ sáng 40). Có vạch qua đường (zebra), vòng xuyến cỏ bên phải, nhà ở xa, sương mờ. Một xe sau đầu bus bật đèn pha (car #6). Người đi trên vạch qua đường ngay trước bus, đúng ngữ cảnh S-01 nhất cả lô. Bus ≈11,0 m, người ≈7,4 m. Không có mưa.
- Nhận xét nhãn: Car #6 (57×36, vis 0,46) cần giữ và bật occluded. Car #2 có box 3×3 với vis 0,00 (7 px), phải lọc. Box bus và person sát. 13 null.
- Cần cải thiện kịch bản: Giữ vị trí này làm mẫu chuẩn. Thêm mưa, và cho 2–3 người cùng qua vạch, trong đó có người xuất phát từ sau bus.

## 26. d5f2d73a.png

![d5f2d73a.png](../data/class_pack/road/qc/rgb/d5f2d73a.png)

![nhãn d5f2d73a.png](../labels_carla/overlay/d5f2d73a.png)

- Hiện trạng: Dưới cầu đường sắt trên cao (lặp với ảnh 20, 23). Bên phải là nhà gạch. Mặt đường ướt phản chiếu đèn. Bus ≈9,5 m, người ≈5,9 m đi trước bánh sau. Xa phía trái, dưới gầm cầu, có một xe rất nhỏ.
- Nhận xét nhãn: Car #4 chỉ 9×4 px tuy vis 1,00, cần lọc theo diện tích. Box bus và person sát. 4 null.
- Cần cải thiện kịch bản: Spawn xe gần hơn (15–40 m) để xe đủ lớn mà gán nhãn. Hạn chế vị trí dưới cầu cạn (đã có 4 ảnh).

## 27. dc597ecd.png

![dc597ecd.png](../data/class_pack/road/qc/rgb/dc597ecd.png)

![nhãn dc597ecd.png](../labels_carla/overlay/dc597ecd.png)

- Hiện trạng: Ảnh tối nhất lô (độ sáng 31). Đường hẹp giữa khối nhà tối bên trái và tường kè bên phải. Đuôi bus cắm vào khối nhà bên trái (vis 0,80). Người mặc đồ tối đứng ở đuôi bus, gần như không nhìn thấy bằng mắt. Mặt đường ướt, có vệt đèn pha bên phải. Box bus bị cắt nên ước lượng ≈12 m có thể lệch.
- Nhận xét nhãn: Person vis 1,00 nhưng tương phản rất thấp, nên giữ làm hard example (người trong bóng tối). Box bus đúng với phần nhìn thấy. 12 null.
- Cần cải thiện kịch bản: Đẩy bus ra khỏi khối nhà. Khung cảnh đêm tối, đường ướt này nên giữ nhưng cần thêm nguồn sáng (đèn đường) để người vẫn còn nhận ra được.

## 28. e04b23dc.png

![e04b23dc.png](../data/class_pack/road/qc/rgb/e04b23dc.png)

![nhãn e04b23dc.png](../labels_carla/overlay/e04b23dc.png)

- Hiện trạng: Phố chung cư, tòa nhà mặt cong nhiều tầng bên phải. Có người thứ hai (#29, áo tối) đứng trên vỉa hè phải. Bus ≈9,3 m; người chính ≈5,7 m đi trước đầu bus. Đường khô, có dải sương sáng ở chân bus. Không mưa.
- Nhận xét nhãn: Box person #29 (40×92, vis 1,00) sát, cần giữ. Box bus và person #3 sát. 35 null (22 car, 13 person) cần loại.
- Cần cải thiện kịch bản: Có người trên vỉa hè là tốt. Tăng số người nhìn thấy được lên 3–5 và cho một người đi xuống lòng đường từ phía sau đầu bus.

## 29. e2d4c819.png

![e2d4c819.png](../data/class_pack/road/qc/rgb/e2d4c819.png)

![nhãn e2d4c819.png](../labels_carla/overlay/e2d4c819.png)

- Hiện trạng: Ngã tư có đèn tín hiệu; một cột trắng đứng ngay sau đầu bus; cây lớn bên trái. Bus ≈10,2 m, người ≈6,6 m đi qua giữa thân bus. Đường khô, sương nhẹ, không mưa, không có xe khác.
- Nhận xét nhãn: Box bus 598×245 (vis 0,982) sát; cột trắng đứng sau đầu bus không bị tính vào mask, đúng. Box person 40×131 sát. 10 null (8 car, 2 person) cần loại: dữ liệu có 8 xe nhưng không xe nào lọt vào khung. Nhãn không thiếu, chỉ là cảnh thiếu xe.
- Cần cải thiện kịch bản: Bố cục giống hệt ảnh 03 và 19 (bus ngang ngã tư, người ở giữa). Nên đổi góc bus (yaw 60–120° thay vì luôn 90°) và đổi vị trí người: trước đầu bus, sau đuôi bus, đang ló ra.

## 30. f49a4e3a.png

![f49a4e3a.png](../data/class_pack/road/qc/rgb/f49a4e3a.png)

![nhãn f49a4e3a.png](../labels_carla/overlay/f49a4e3a.png)

- Hiện trạng: Lặp lại đoạn tường kè đá (ảnh 02, 13, 15), lại có vệt đèn pha tròn trên tường do xe khuất sau bus. Bên trái có cột đèn đường và dãy nhà. Bus ≈11,1 m, người ≈7,4 m trước đầu bus. Đường hơi ướt, có sương, không mưa.
- Nhận xét nhãn: Car #2 (81×11, vis 0,09) là dải dưới gầm bus, phải lọc. Box bus và person sát. 34 null.
- Cần cải thiện kịch bản: Frame thứ 6 ở cùng vị trí. Bỏ bớt, hoặc giữ nhưng đổi thời điểm để chiếc xe đang bật đèn ló ra khỏi đuôi bus.

## Tổng kết cả lô

**Số liệu chung (30 ảnh):**
- `objects.json` có 533 object nhưng chỉ 76 object có box: 30 bus, 32 person, 14 car. 457 object (86%) là null.
- Xe con nhìn thấy được với kích thước dùng được chỉ có ở 6 ảnh (04, 07, 13, 14, 21, 25).
- Người thứ hai nhìn thấy được chỉ có ở 2 ảnh (16, 28).
- Có 8 box rác cần lọc (dưới 20 px hoặc visibility < 0,1): ảnh 05 #4, 07 #7, 08 #2, 13 #2, 21 #2, 25 #2, 26 #4, 30 #2. Box sát nhất ngưỡng là 13 #17.
- Bus cách xe ≈8,8–12 m. 7/30 ảnh có bus gần hơn 9,5 m (02, 05, 12, 18, 21, 23, 28).

- 3 vấn đề lặp lại nhiều nhất:
  1. **Không có mưa.** Cả 30/30 ảnh không có hạt mưa, vệt mưa hay giọt nước trên kính. Chỉ khoảng 1/3 ảnh có mặt đường ướt phản chiếu (07, 08, 13, 15, 21, 23, 26, 27). Trời đen đều như nửa đêm chứ không giống chập tối ở −8°. Tham số `rain 42` hoặc không được áp dụng, hoặc quá yếu để thấy trên camera. Thêm vào đó 7/30 ảnh nằm dưới mái che (hầm 08, 22, 24; cầu cạn 20, 21, 23, 26) nên không thể có mưa trước ống kính.
  2. **Thiếu đa dạng, không có ca che khuất người.** 30/30 ảnh dùng cùng một bus trắng sọc xanh chữ "CARLA" nằm vuông góc ≈90°. Người chính luôn là cùng một mẫu người áo nâu, luôn đi phía trước bus, cách camera 5–8 m, visibility = 1,00 ở cả 30 ảnh. Ca hiếm mà S-01 nhắm tới (người bị bus che, ló ra từ sau bus) hoàn toàn không có. Nền cảnh lặp lại: 6 ảnh cùng đoạn tường kè đá, 4 ảnh dưới cầu cạn, 3 ảnh trong hầm, 3 ảnh ngã tư đèn đỏ có bố cục gần như giống nhau.
  3. **Lỗi đặt bus và mật độ "ảo".**
     - Bus đâm hoặc xuyên vào vật tĩnh ở ảnh 02 (tường), 20 (trụ cầu), 22 (tường hầm), 24 (trụ xuyên thân xe), 27 (khối nhà).
     - Bus leo lên vỉa hè ở ảnh 05, nằm trên khúc cua ở ảnh 10.
     - Bus có bánh lơ lửng hoặc lún ở ảnh 15 và 24.
     - Dữ liệu có tới 30 car và 13 person trong một frame, nhưng khung hình gần như trống: xe chỉ lộ thành dải mỏng dưới gầm bus, nên sinh ra nhãn rác.
     - "Xe con phía trước" theo S-01 không xuất hiện trong ảnh nào.
- Tình huống còn thiếu:
  - Người ló ra một phần từ đầu hoặc đuôi bus (visibility 0,2–0,7).
  - Trẻ em, người cầm ô hoặc mặc áo mưa, nhóm nhiều người cùng qua đường, người đi xe máy (đặc trưng Việt Nam).
  - Xe con dẫn đầu trong làn của ego, cùng với bus che khuất.
  - Mưa thật: hạt mưa, kính ướt, vũng nước phản chiếu đèn pha.
  - Ánh sáng chạng vạng thật, ngược sáng, sương dày.
  - Bus ở góc chéo hoặc xa 15–20 m, bus đang dừng đón khách ở trạm.
  - Nhiều loại xe che khuất khác (xe tải, xe van).
- Đề xuất kịch bản cho lần chạy sau (S-01b):
  - **Thời tiết:** `precipitation` 80, `precipitation_deposits` 60, `wetness` 70, `wind_intensity` 30 (cho mưa rơi xiên). Bật hiệu ứng giọt nước trên ống kính. Giữ `sun_altitude_angle` −8° nhưng kiểm tra ảnh thử có còn ánh chạng vạng; thêm 20% frame ở −2° và 20% ở −20° để có dải ánh sáng.
  - **Vị trí:** chọn ≥ 15 vị trí ngoài trời khác nhau của Town03, tối đa 8 frame mỗi vị trí. Loại spawn point có mái che (raycast lên trời) và đoạn đường cong. Ưu tiên vạch qua đường và trạm bus.
  - **Bus:** tâm bus cách 10–14 m, yaw 60–120°. Kiểm tra va chạm với static mesh và vỉa hè trước khi ghi frame. Thêm vật che khác (xe tải `carlacola`, xe van) cho 30% frame.
  - **Người đi bộ:** chọn ngẫu nhiên blueprint walker, ≥ 30% là trẻ em, đa dạng quần áo. Script người xuất phát sau bus rồi bước ra; ghi frame mỗi 0,25 s để có đủ dải visibility 0 → 1. Thêm 3–6 người trên vỉa hè trong khung.
  - **Mật độ:** spawn 40 xe và 20 người trong bán kính 60 m quanh ego, kèm một xe con trong làn ego cách 6–8 m. Log số actor thực tế mỗi frame.
  - **Nhãn:** xuất file huấn luyện đã lọc theo quy tắc ở đầu report (bỏ null, cạnh < 20 px, car vis < 0,25; gắn occluded/truncated). Kiểm tra ngẫu nhiên 10% overlay.
