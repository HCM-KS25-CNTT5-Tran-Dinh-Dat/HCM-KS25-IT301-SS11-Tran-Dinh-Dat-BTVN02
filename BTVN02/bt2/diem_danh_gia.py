"""Điểm đánh giá trung bình của tài xế Xanh SM và cảnh báo tài xế cần nhắc nhở."""


def normalize(code):
    """Có sẵn. Mã tài xế chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_stars(stars):
    """Có sẵn. Số sao hợp lệ: số nguyên từ 1 đến 5."""
    return isinstance(stars, int) and 1 <= stars <= 5


def averages_v1(ratings, drivers):
    """Giải pháp 1: lần lượt xét từng tài xế và quét toàn bộ đánh giá.

    Lọc/chuẩn hóa đánh giá hợp lệ một lần, sau đó mỗi tài xế quét danh sách
    đã chuẩn hóa. Thời gian O(n * k), bộ nhớ phụ O(n + k).
    """
    valid_ratings = []
    for driver_code, stars in ratings:
        if is_valid_stars(stars):
            valid_ratings.append((normalize(driver_code), stars))

    result = {}
    for driver in drivers:
        normalized_driver = normalize(driver)
        total = 0
        count = 0

        for rated_driver, stars in valid_ratings:
            if rated_driver == normalized_driver:
                total += stars
                count += 1

        if count == 0:
            result[normalized_driver] = (None, 0)
        else:
            result[normalized_driver] = (round(total / count, 2), count)

    return result


def averages_v2(ratings, drivers):
    """Giải pháp 2: gom tổng và số lượt bằng dict trong một lần quét.

    Mỗi đánh giá hợp lệ được chuẩn hóa và cộng dồn nếu tài xế thuộc danh sách
    cần xét. Thời gian trung bình O(n + k), bộ nhớ phụ O(k).
    """
    totals = {}
    counts = {}

    for driver in drivers:
        normalized_driver = normalize(driver)
        totals[normalized_driver] = 0
        counts[normalized_driver] = 0

    for driver_code, stars in ratings:
        if not is_valid_stars(stars):
            continue

        normalized_driver = normalize(driver_code)
        if normalized_driver in totals:
            totals[normalized_driver] += stars
            counts[normalized_driver] += 1

    result = {}
    for driver in drivers:
        normalized_driver = normalize(driver)
        count = counts[normalized_driver]
        if count == 0:
            result[normalized_driver] = (None, 0)
        else:
            result[normalized_driver] = (
                round(totals[normalized_driver] / count, 2),
                count,
            )

    return result


def warning_lines(ratings, drivers, threshold):
    """Tạo cảnh báo theo kết quả giải pháp 2.

    Chỉ cảnh báo tài xế có ít nhất 3 lượt hợp lệ và điểm trung bình dưới
    threshold. Thời gian O(n + k), bộ nhớ phụ O(k) ngoài danh sách kết quả.
    """
    averages = averages_v2(ratings, drivers)
    lines = []

    for driver in drivers:
        normalized_driver = normalize(driver)
        average, count = averages[normalized_driver]
        if count >= 3 and average < threshold:
            lines.append(
                f"{normalized_driver}: {average} sao ({count} đánh giá) - cần nhắc nhở"
            )

    if not lines:
        return ["Không có tài xế cần nhắc nhở"]
    return lines


if __name__ == "__main__":
    ratings = [("TX1001", 5), ("TX1002", 3), ("tx1001 ", 4), ("TX1003", 4), ("TX1002", 4), ("TX1002", 3),
               ("TX1003", 6), ("TX1003", 3), ("TX1002", 0), ("TX1009", 5), ("TX1003", 4), ("TX1001", 5)]
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    print(averages_v2(ratings, drivers))
    for line in warning_lines(ratings, drivers, 3.8):
        print(line)
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))
