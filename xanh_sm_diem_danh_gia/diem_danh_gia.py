"""Tính điểm đánh giá trung bình tài xế và cảnh báo chất lượng (Xanh SM)."""


def normalize(code: str) -> str:
    """Có sẵn: Chuẩn hóa mã tài xế (bỏ khoảng trắng hai đầu và viết hoa)."""
    return code.strip().upper()


def is_valid_stars(stars: object) -> bool:
    """Có sẵn: Kiểm tra số sao hợp lệ (số nguyên từ 1 đến 5, không nhận bool/float/str)."""
    return type(stars) is int and 1 <= stars <= 5


def averages_v1(
    ratings: list[tuple[str, object]],
    drivers: list[str],
) -> dict[str, tuple[float | None, int]]:
    """Giải pháp 1 (Duyệt lồng nhau - Brute Force):
    Ý tưởng: Lọc và chuẩn hóa các đánh giá hợp lệ, sau đó với từng tài xế trong `drivers`,
    duyệt lại toàn bộ danh sách đánh giá để cộng dồn số sao và đếm số lượt đánh giá.
    Độ phức tạp: Thời gian O(k * n), Bộ nhớ phụ O(n + k) với n = len(ratings), k = len(drivers).
    """
    cleaned_ratings = [
        (normalize(raw_id), stars)
        for raw_id, stars in ratings
        if is_valid_stars(stars)
    ]

    result: dict[str, tuple[float | None, int]] = {}
    for raw_driver in drivers:
        driver = normalize(raw_driver)
        if driver in result:
            continue

        total_stars = 0
        valid_count = 0
        for rated_driver, stars in cleaned_ratings:
            if rated_driver == driver:
                total_stars += stars
                valid_count += 1

        if valid_count == 0:
            result[driver] = (None, 0)
        else:
            result[driver] = (round(total_stars / valid_count, 2), valid_count)

    return result


def averages_v2(
    ratings: list[tuple[str, object]],
    drivers: list[str],
) -> dict[str, tuple[float | None, int]]:
    """Giải pháp 2 (Bảng băm - Một lần duyệt):
    Ý tưởng: Khởi tạo dict `stats` cho các tài xế trong `drivers` (giữ đúng thứ tự),
    sau đó duyệt `ratings` đúng một lần để cộng dồn [tổng_sao, số_đánh_giá] với tra cứu O(1).
    Độ phức tạp: Thời gian O(n + k) trung bình, Bộ nhớ phụ O(k) với n = len(ratings), k = len(drivers).
    """
    stats: dict[str, list[int]] = {}
    for raw_driver in drivers:
        driver = normalize(raw_driver)
        if driver not in stats:
            stats[driver] = [0, 0]

    for raw_id, stars in ratings:
        if not is_valid_stars(stars):
            continue
        driver = normalize(raw_id)
        if driver in stats:
            stats[driver][0] += stars
            stats[driver][1] += 1

    result: dict[str, tuple[float | None, int]] = {}
    for driver, (total_stars, valid_count) in stats.items():
        if valid_count == 0:
            result[driver] = (None, 0)
        else:
            result[driver] = (round(total_stars / valid_count, 2), valid_count)

    return result


def warning_lines(
    ratings: list[tuple[str, object]],
    drivers: list[str],
    threshold: float,
) -> list[str]:
    """Trả về danh sách dòng nhắc nhở cho tài xế có >= 3 đánh giá hợp lệ và điểm < threshold.
    Ý tưởng: Dùng `averages_v2` (O(n + k)) để tính điểm trung bình rồi lọc theo ngưỡng.
    Độ phức tạp: Thời gian O(n + k) trung bình, Bộ nhớ phụ O(k).
    """
    avg_by_driver = averages_v2(ratings, drivers)
    lines: list[str] = []

    for driver, (avg, count) in avg_by_driver.items():
        if count >= 3 and avg is not None and avg < threshold:
            lines.append(f"{driver}: {avg:.2f} sao ({count} đánh giá) - cần nhắc nhở")

    if not lines:
        return ["Không có tài xế cần nhắc nhở"]
    return lines


if __name__ == "__main__":
    sample_drivers = ["TX1001", "tx1002", " TX1003 ", "TX1004"]
    sample_ratings = [
        ("TX1001", 5),
        ("tx1002", 3),
        ("TX1003", 4),
        ("TX1001", 0),       # Bẫy 1: sao = 0 (bỏ qua)
        (" TX1001 ", 5),
        ("TX1002", 4),
        ("TX1003", 3),
        ("TX9999", 1),       # Bẫy 4: tài xế ngoài danh sách (bỏ qua)
        ("TX1001", 4),
        ("TX1002", 3),
        ("tx1003", 4),
        ("TX1004", "5"),     # Bẫy 1: sao dạng chuỗi (bỏ qua)
    ]

    res_v1 = averages_v1(sample_ratings, sample_drivers)
    res_v2 = averages_v2(sample_ratings, sample_drivers)

    print(res_v2)
    for line in warning_lines(sample_ratings, sample_drivers, 4.0):
        print(line)
    print(res_v1 == res_v2)
