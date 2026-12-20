import random
import time
import pytest
from diem_danh_gia import averages_v1, averages_v2, warning_lines


@pytest.mark.parametrize("avg_fn", [averages_v1, averages_v2])
def test_bay_1_so_sao_sai(avg_fn):
    drivers = ["TX1001"]
    ratings = [
        ("TX1001", 0),
        ("TX1001", 6),
        ("TX1001", 4.5),
        ("TX1001", "5"),
        ("TX1001", True),
        ("TX1001", 4),
    ]
    assert avg_fn(ratings, drivers) == {"TX1001": (4.0, 1)}


@pytest.mark.parametrize("avg_fn", [averages_v1, averages_v2])
def test_bay_2_chua_co_danh_gia(avg_fn):
    drivers = ["TX1001", "TX1002"]
    ratings = [("TX1001", 0), ("TX1002", "5")]
    assert avg_fn(ratings, drivers) == {"TX1001": (None, 0), "TX1002": (None, 0)}
    assert warning_lines(ratings, drivers, 5.0) == ["Không có tài xế cần nhắc nhở"]


def test_bay_3_it_danh_gia():
    drivers = ["TX1001", "TX1002"]
    ratings = [
        ("TX1001", 1),
        ("TX1001", 2),   # Chỉ có 2 đánh giá thấp -> chưa cảnh báo
        ("TX1002", 2),
        ("TX1002", 2),
        ("TX1002", 2),   # Đủ 3 đánh giá thấp -> cảnh báo
    ]
    assert warning_lines(ratings, drivers, 3.5) == [
        "TX1002: 2.00 sao (3 đánh giá) - cần nhắc nhở"
    ]


@pytest.mark.parametrize("avg_fn", [averages_v1, averages_v2])
def test_bay_4_viet_khac_kieu_va_ngoai_danh_sach(avg_fn):
    drivers = [" tx1001 ", "TX1002"]
    ratings = [
        ("TX1001", 5),
        ("tx1001", 4),
        ("TX9999", 1),
        ("TX9999", 1),
        ("TX9999", 1),
    ]
    assert avg_fn(ratings, drivers) == {"TX1001": (4.5, 2), "TX1002": (None, 0)}


def test_bay_5_tuan_lon():
    rng = random.Random(123)
    drivers = [f"TX{i:05d}" for i in range(20_000)]
    ratings = [(f"TX{rng.randrange(22_000):05d}", rng.randint(1, 5)) for _ in range(200_000)]
    start = time.perf_counter()
    lines = warning_lines(ratings, drivers, 3.5)
    elapsed = time.perf_counter() - start
    assert elapsed < 2.0
    assert len(lines) > 0


def test_hai_giai_phap_khop_200_bo_ngau_nhien():
    for seed in range(200):
        rng = random.Random(seed)
        k = rng.randint(1, 15)
        n = rng.randint(0, 60)
        drivers = [rng.choice([f"TX{i:02d}", f" tx{i:02d} "]) for i in range(k)]
        ratings = [
            (
                rng.choice([f"TX{rng.randrange(k + 3):02d}", f"tx{rng.randrange(k + 3):02d} "]),
                rng.choice([1, 2, 3, 4, 5, 0, 6, 4.5, "5", True, None]),
            )
            for _ in range(n)
        ]
        assert averages_v1(ratings, drivers) == averages_v2(ratings, drivers)
