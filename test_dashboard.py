
import json
import pandas as pd
import pytest

import app


@pytest.fixture
def sample_config():
    return {
        "data_file": "library_sales.csv",
        "page_title": "Library Sales Dashboard",
        "page_icon": "📚",
        "default_chart": "Line Chart",
        "date_column": "Date",
        "category_column": "Book_Category",
        "sales_column": "Revenue",
        "quantity_column": "Books_Sold"
    }


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "Date": ["2025-01-01", "2025-02-01"],
        "Book_Category": ["Programming", "Fiction"],
        "Books_Sold": [100, 80],
        "Revenue": [20000, 12000]
    })


def test_load_config():
    config = app.load_config()
    assert "data_file" in config
    assert "sales_column" in config


def test_load_sales_data(sample_config, sample_data, tmp_path, monkeypatch):
    sample_data.to_csv(tmp_path / "library_sales.csv", index=False)
    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    data = app.load_sales_data(sample_config)

    assert len(data) == 2
    assert "Revenue" in data.columns


def test_empty_dataset(sample_config, tmp_path, monkeypatch):
    pd.DataFrame(columns=[
        "Date", "Book_Category", "Books_Sold", "Revenue"
    ]).to_csv(tmp_path / "library_sales.csv", index=False)

    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    with pytest.raises(ValueError, match="empty"):
        app.load_sales_data(sample_config)


def test_missing_columns(sample_config, tmp_path, monkeypatch):
    pd.DataFrame({
        "Date": ["2025-01-01"],
        "Revenue": [1000]
    }).to_csv(tmp_path / "library_sales.csv", index=False)

    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    with pytest.raises(ValueError, match="missing"):
        app.load_sales_data(sample_config)


def test_missing_values(sample_config, tmp_path, monkeypatch):
    pd.DataFrame({
        "Date": ["2025-01-01"],
        "Book_Category": [None],
        "Books_Sold": [10],
        "Revenue": [1000]
    }).to_csv(tmp_path / "library_sales.csv", index=False)

    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    with pytest.raises(ValueError, match="missing"):
        app.load_sales_data(sample_config)


def test_wrong_data_type(sample_config, tmp_path, monkeypatch):
    pd.DataFrame({
        "Date": ["2025-01-01"],
        "Book_Category": ["Fiction"],
        "Books_Sold": ["invalid"],
        "Revenue": [1000]
    }).to_csv(tmp_path / "library_sales.csv", index=False)

    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    with pytest.raises((ValueError, TypeError)):
        app.load_sales_data(sample_config)


def test_negative_values(sample_config, tmp_path, monkeypatch):
    pd.DataFrame({
        "Date": ["2025-01-01"],
        "Book_Category": ["Fiction"],
        "Books_Sold": [-10],
        "Revenue": [1000]
    }).to_csv(tmp_path / "library_sales.csv", index=False)

    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    with pytest.raises(ValueError, match="Negative"):
        app.load_sales_data(sample_config)


def test_large_dataset(sample_config, tmp_path, monkeypatch):
    large_data = pd.DataFrame({
        "Date": ["2025-01-01"] * 100001,
        "Book_Category": ["Fiction"] * 100001,
        "Books_Sold": [10] * 100001,
        "Revenue": [1000] * 100001
    })

    large_data.to_csv(tmp_path / "library_sales.csv", index=False)
    monkeypatch.setattr(app, "BASE_DIR", tmp_path)

    data = app.load_sales_data(sample_config)

    assert len(data) == 100001
