# Backend development documentation

## Project structure
The code is divided into these main directories:
- [api](../backend/api/) contains the FastAPI app of the LLM assistant server
    - [routers](../backend/api/routers/) hold the endpoints, one file per group of endpoints, with their request models
    - [llm_assistant_service.py](../backend/api/llm_assistant_service.py) runs the LLM assistant on one worker thread, so the endpoints never run two generations at once
    - [start_api.py](../backend/start_api.py) at the backend root builds the dependencies and starts the server
- [definitions](../backend/definitions/) contain definitions of constant variables and enums
- [text_filtering](../backend/text_filtering/) contain semantic and syntactic algorithm for domain description filtering
- [utils](../backend/utils/) contain scripts used by the LLM assistant server
    - all these scripts are briefly described:
        - [here separately](../backend/utils/README.md)
        - later on in [the control flow of the architecture](architecture.md#llm-assistant-workflow)
- [tests](../backend/tests/) contain pytest tests that check the correctness of some components
    - all these tests are briefly described:
        - [here separately](../backend/tests/README.md)
        - later on in [the control flow of the architecture](architecture.md#llm-assistant-workflow)
- [data_processing](../backend/data_processing/) contain scripts for experimenting with different configurations such as different prompts, text filtering strategies, LLMs, etc.
    - scripts in the [generation](../backend/data_processing/generation/) directory are used for generating test data
        - [here is a brief description of each script](../backend/data_processing/generation/README.md)
    - scripts in the [evaluation](../backend/data_processing/evaluation/) directory are used for evaluating manually filled in data based on the generated test data
        - [here is a brief description of each script](../backend/data_processing/evaluation/README.md)
    - here is a description of the [manual evaluation workflow of LLM suggestions](../backend/data_processing/README.md)

<br/>

## LLM assistant server
- we are using:
    - [FastAPI](https://fastapi.tiangolo.com/) version 0.165 served by [Uvicorn](https://www.uvicorn.org/)
        - the request bodies are [Pydantic](https://docs.pydantic.dev/) models, so a body that does not match the schema gets a `422` response with the reason
    - [Python](https://www.python.org/) version 3.13
    - [uv](https://docs.astral.sh/uv/) to manage the Python version, the virtual environment and the dependencies
        - `backend/pyproject.toml` lists the dependencies and `backend/uv.lock` pins their versions

- [here is documentation of our API endpoints](api-endpoints.md)
    - the running server also serves the interactive documentation at `/docs/swagger`

<br/>

## LLM server
- we are using [llama.cpp server](https://github.com/ggerganov/llama.cpp/blob/master/examples/server)
    - it is a fast, lightweight, pure C/C++ HTTP server based on httplib, nlohmann::json and llama.cpp

- our LLM assistant server communicates with the LLM server via [OpenAI API](https://github.com/openai/openai-openapi)
    - bellow [this link](https://github.com/ggerganov/llama.cpp/blob/master/examples/server/README.md#result-json-1) is an example of how to send request in Python via OpenAI API