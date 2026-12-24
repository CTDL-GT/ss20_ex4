"""Nghiep vu bang ke buu pham Viettel Post."""

import re


def check_time(time_text):
    """Tra ve True neu gio dung HH:MM va nam trong khoang 06:00-21:00."""
    if not isinstance(time_text, str) or re.fullmatch(r"\d{2}:\d{2}", time_text) is None:
        return False
    hour, minute = map(int, time_text.split(":"))
    if minute > 59:
        return False
    return 6 * 60 <= hour * 60 + minute <= 21 * 60


def make_offices():
    """Tao du lieu mau gom ten va danh sach (gio nhan, ma buu pham)."""
    return [
        {"name": "Cầu Giấy", "parcels": [
            ("07:10", "VP1001"), ("08:00", "VP1003"), ("10:00", "VP1004")
        ]},
        {"name": "Hà Đông", "parcels": [
            ("07:10", "VP1002"), ("09:00", "VP1005")
        ]},
        {"name": "Long Biên", "parcels": [
            ("06:30", "VP1006"), ("08:30", "VP1007"), ("11:30", "VP1008")
        ]},
    ]


def merge_two(left, right):
    """Tron hai danh sach da tang theo gio; tra ve (danh sach moi, so so sanh)."""
    merged = []
    left_index = right_index = comparisons = 0
    while left_index < len(left) and right_index < len(right):
        comparisons += 1
        if left[left_index][0] <= right[right_index][0]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1
    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged, comparisons


def merge_all(offices):
    """Tron lan luot cac buu cuc, khong thay doi du lieu dau vao.

    Tra ve (danh sach cac (gio, ma), tong so phep so sanh).
    """
    result = []
    total_comparisons = 0
    for office in offices:
        result, comparisons = merge_two(result, office["parcels"])
        total_comparisons += comparisons
    return result, total_comparisons


def receive_parcel(offices, office_number, parcel_code, receive_time):
    """Them mot buu pham; tra ve None neu thanh cong, hoac chuoi loi."""
    if not isinstance(office_number, int) or not 1 <= office_number <= len(offices):
        return f"Bưu cục phải từ 1 đến {len(offices)}"

    normalized_code = parcel_code.upper() if isinstance(parcel_code, str) else ""
    if re.fullmatch(r"VP\d{4}", normalized_code) is None:
        return "Mã bưu phẩm phải có dạng VP và 4 chữ số"

    for office in offices:
        for _, existing_code in office["parcels"]:
            if existing_code.upper() == normalized_code:
                return f"Mã bưu phẩm đã có: {normalized_code}"

    if not check_time(receive_time):
        return "Giờ phải có dạng HH:MM từ 06:00 đến 21:00"

    office = offices[office_number - 1]
    if office["parcels"] and receive_time < office["parcels"][-1][0]:
        return ("Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục "
                f"({office['parcels'][-1][0]})")

    office["parcels"].append((receive_time, normalized_code))
    return None


def parcels_in_range(manifest, start_time, end_time):
    """Loc bang ke theo khoang gio dong; tra ve list moi hoac chuoi loi."""
    if not check_time(start_time):
        return "Giờ bắt đầu phải có dạng HH:MM từ 06:00 đến 21:00"
    if not check_time(end_time):
        return "Giờ kết thúc phải có dạng HH:MM từ 06:00 đến 21:00"
    if start_time > end_time:
        return "Giờ bắt đầu không được muộn hơn giờ kết thúc"
    return [parcel for parcel in manifest if start_time <= parcel[0] <= end_time]
