from httpx import AsyncClient


async def test_index_answers_the_server_name(api: AsyncClient) -> None:
    response = await api.get("/")

    assert response.status_code == 200
    assert "LLM assistant server" in response.text
