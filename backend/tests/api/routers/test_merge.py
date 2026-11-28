from httpx import AsyncClient


async def test_merge_original_texts_merges_overlapping_ranges(api: AsyncClient) -> None:
    body = {"originalTextIndexesObject": [{"indexes": [0, 10], "label": "l1"}, {"indexes": [5, 15], "label": "l2"}]}

    response = await api.post("/merge_original_texts", json=body)

    assert response.status_code == 200
    assert response.json() == [[0, 4, "l1"], [5, 10, "l1, l2"], [11, 15, "l2"]]


async def test_merge_original_texts_with_three_indexes_answers_422(api: AsyncClient) -> None:
    body = {"originalTextIndexesObject": [{"indexes": [0, 5, 10], "label": "l1"}]}

    response = await api.post("/merge_original_texts", json=body)

    assert response.status_code == 422
