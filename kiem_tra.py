"""Bo kiem tra nhanh cac yeu cau chinh va luong CLI."""

import subprocess
import sys
import unittest

from bang_ke import make_offices, merge_all, parcels_in_range, receive_parcel


class TestBangKe(unittest.TestCase):
    def test_merge_stable_count_and_preservation(self):
        offices = make_offices()
        before = [[*office["parcels"]] for office in offices]
        manifest, comparisons = merge_all(offices)
        self.assertEqual(comparisons, 11)
        self.assertEqual(manifest[1:3], [("07:10", "VP1001"), ("07:10", "VP1002")])
        self.assertEqual([office["parcels"] for office in offices], before)

    def test_empty_and_one_office_returns_new_list(self):
        self.assertEqual(merge_all([]), ([], 0))
        offices = [{"name": "Trống", "parcels": []}]
        result, comparisons = merge_all(offices)
        self.assertEqual((result, comparisons), ([], 0))
        self.assertIsNot(result, offices[0]["parcels"])

    def test_validation_order_and_range(self):
        offices = make_offices()
        self.assertEqual(receive_parcel(offices, 99, "bad", "bad"), "Bưu cục phải từ 1 đến 3")
        self.assertEqual(receive_parcel(offices, 1, "bad", "bad"), "Mã bưu phẩm phải có dạng VP và 4 chữ số")
        self.assertEqual(receive_parcel(offices, 1, "vp1001", "bad"), "Mã bưu phẩm đã có: VP1001")
        self.assertEqual(receive_parcel(offices, 1, "VP1011", "05:00"), "Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
        self.assertEqual(receive_parcel(offices, 3, "VP1011", "11:00"), "Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)")
        self.assertEqual(parcels_in_range([], "09:00", "08:00"), "Giờ bắt đầu không được muộn hơn giờ kết thúc")

    def test_cli_full_input_and_messages(self):
        input_text = "1\n2\n2\nvp1009\n09:30\n2\n1\nVP1001\n12:00\n2\n3\nVP1010\n11:00\n9\n5\n"
        result = subprocess.run(
            [sys.executable, "main.py"], input=input_text, text=True,
            capture_output=True, check=True,
        )
        self.assertIn("1. Cầu Giấy: 3 bưu phẩm", result.stdout)
        self.assertIn("Đã nhận VP1009 tại bưu cục Hà Đông", result.stdout)
        self.assertIn("Lỗi: Mã bưu phẩm đã có: VP1001", result.stdout)
        self.assertIn("Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)", result.stdout)
        self.assertIn("Lỗi: Vui lòng chọn chức năng từ 1 đến 5", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
