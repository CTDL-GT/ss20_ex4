"""Giao dien dong lenh cho bang ke buu pham."""

from bang_ke import make_offices, merge_all, parcels_in_range, receive_parcel


def show_menu():
    print("===== VIETTEL POST - BẢNG KÊ BƯU PHẨM =====")
    print("1. Xem các bưu cục")
    print("2. Nhận bưu phẩm")
    print("3. Xem bảng kê chung")
    print("4. Xem bưu phẩm trong khung giờ")
    print("5. Thoát")


def main():
    offices = make_offices()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            for index, office in enumerate(offices, start=1):
                print(f"{index}. {office['name']}: {len(office['parcels'])} bưu phẩm")
        elif choice == "2":
            office_text = input("Bưu cục số: ").strip()
            try:
                office_number = int(office_text)
            except ValueError:
                office_number = -1
            parcel_code = input("Mã bưu phẩm: ").strip()
            receive_time = input("Giờ nhận (HH:MM): ").strip()
            error = receive_parcel(offices, office_number, parcel_code, receive_time)
            if error:
                print(f"Lỗi: {error}")
            else:
                normalized_code = parcel_code.upper()
                print(f"Đã nhận {normalized_code} tại bưu cục {offices[office_number - 1]['name']}")
        elif choice == "3":
            manifest, comparisons = merge_all(offices)
            if manifest:
                for receive_time, parcel_code in manifest:
                    print(f"{receive_time} {parcel_code}")
            print(f"Tổng {len(manifest)} bưu phẩm, {comparisons} phép so sánh")
        elif choice == "4":
            start_time = input("Giờ bắt đầu (HH:MM): ").strip()
            end_time = input("Giờ kết thúc (HH:MM): ").strip()
            manifest, _ = merge_all(offices)
            result = parcels_in_range(manifest, start_time, end_time)
            if isinstance(result, str):
                print(f"Lỗi: {result}")
            elif not result:
                print("Không có bưu phẩm trong khung giờ này")
            else:
                for receive_time, parcel_code in result:
                    print(f"{receive_time} {parcel_code}")
        elif choice == "5":
            break
        else:
            print("Lỗi: Vui lòng chọn chức năng từ 1 đến 5")


if __name__ == "__main__":
    main()
