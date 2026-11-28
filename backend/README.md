## Backend general info

The backend is a [uv](https://docs.astral.sh/uv/) project. The `pyproject.toml` lists the dependencies and `uv.lock` pins every package, so each install gets the same versions.

To use any of the backend scripts:

- [install uv](https://docs.astral.sh/uv/getting-started/installation/) if you haven't already
    - uv downloads the Python version from `.python-version` by itself

- change directory to the `backend`:

      cd backend

- create the virtual environment and install the dependencies:

      uv sync

- run every script through `uv run`, which uses the virtual environment without activating it:

      uv run python start_api.py

- to add or upgrade a dependency, edit `pyproject.toml` and run `uv lock`, then commit both files

- note: `uv sync` installs the PyTorch build that PyPI serves for your platform
    - on Linux this is the CUDA build, which the semantic text filtering uses
    - if you want a CPU-only build, follow the [uv guide for PyTorch](https://docs.astral.sh/uv/guides/integration/pytorch/)

<br/>


## Settings
- the backend loads its settings from the `backend/.env` file, [.env.example](.env.example) lists every variable with its default value
- to change a setting, copy the example file and edit the copy:

      cp .env.example .env

- a missing `.env` file or a missing variable keeps the default value
- an environment variable overrides the value from the `.env` file
- git ignores the `.env` file, so your values stay local


<br/>


## How to run LLM assistant server
- download a model for syntactic text filtering from [this page](https://lindat.mff.cuni.cz/repository/xmlui/handle/11858/00-097C-0000-0023-68D9-0)
    - here is a [link to download model english-morphium-wsj-140407.zip](https://lindat.mff.cuni.cz/repository/xmlui/bitstream/handle/11858/00-097C-0000-0023-68D9-0/english-morphium-wsj-140407.zip?sequence=3&isAllowed=y)
    - extract the zip file into the `backend/models` directory, git ignores this directory
    - if you keep the `.tagger` file somewhere else, set its path in the `MORPHODITA_TAGGER_PATH` variable, see [Settings](#settings)
- note: the model for semantic text filtering will download automatically

- run python server

      uv run python start_api.py
    - default port is 5000
    - different port can be set in the `API_PORT` variable, see [Settings](#settings)
    - the `--port` argument overrides the `API_PORT` variable
    - the interactive API documentation is served at `/docs/swagger`, the OpenAPI schema at `/docs/openapi.json`
    - if you are using our frontend, then make sure that it is sending requests to the corresponding port which can be set in the `REACT_APP_BASE_URL` variable, see the [frontend README](../frontend/conceptual-model-editor-assistant/README.md)
    - if you encounter some error, check `logs` directory: each run writes one `.jsonl` file with one JSON object per line (`timestamp` in UTC, `level`, `logger`, `message`)


<br/>

## How to run LLM server powered by llama.cpp

- clone [llama.cpp repository](https://github.com/ggerganov/llama.cpp):

      git clone https://github.com/ggerganov/llama.cpp.git

- change directory to `llama.cpp` directory

      cd llama.cpp

- [here is a detailed guide on how to build llama.cpp with different configurations](https://github.com/ggerganov/llama.cpp?tab=readme-ov-file#build)
    - we will show only how to run llama.cpp server on Linux with CUDA

- build llama.cpp server:
    - update CUDA to at least version 11.7.1
    - install compatible version of [nvidia-cuda-toolkit](https://developer.nvidia.com/cuda-downloads)

          make llama-server LLAMA_CUDA=1
    - note: this takes a while
    - if this does not work, check the documentation in the [llama.cpp repository](https://github.com/ggerganov/llama.cpp)

- download one of the [supported models](https://github.com/ggerganov/llama.cpp#description) in `GGUF` format
    - make sure that the LLM fits in your GPU (or GPUs) otherwise the LLM will generate the output very slowly

- inside [llm_server.sh](llm_server.sh):
    - set corresponding `MODEL_PATH` variable
    - set corresponding `CHAT_TEMPLATE` variable

- for more information check the [llama.cpp server documentation](https://github.com/ggerganov/llama.cpp/blob/master/examples/server/README.md)

- change directory back to the `backend` directory

      cd ..

- run the LLM server:

      ./llm_server.sh
    - the default port is 8080 and can be changed via the `PORT` variable
        - when changing the port, set the corresponding `LLM_BACKEND_URL` variable, see [Settings](#settings)
    - note: loading a LLM for the first time is slow


<br/>

## How to run the tests
- run every test:

      uv run pytest

- run one test file, for example [test_original_text_finder.py](tests/utils/test_original_text_finder.py):

      uv run pytest tests/utils/test_original_text_finder.py


<br/>

## How to run text filtering scripts
- you can run these scripts without any arguments and then a default simple example will be used
    - note that when a sentence starts with a pronoun then it gets a reference to the previous sentence
    - example:
        - inputed class: "student"
        - inputed text: "Students are at school. They are studying."
        - in this case the second sentence won't be removed because it has reference to the first sentence that talks about the students

- how to run the syntactic algorithm with arguments:

      uv run python -m text_filtering.syntactic_text_filterer --clss [class name used for filtering] --text [text to filter]

- how to run the semantic algorithm with arguments:

      uv run python -m text_filtering.semantic_text_filterer --clss [class name used for filtering] --text [text to filter]


<br/>

## How to run data processing scripts
- these scripts are usually used in the order described [here](../backend/data_processing/README.md)
- only the script [../backend/data_processing/evaluation/evaluate_relevant_text_finder.py](../backend/data_processing/evaluation/evaluate_relevant_text_finder.py) takes any arguments and is run like this:

      uv run python -m data_processing.evaluation.evaluate_relevant_text_finder --filtering [filtering variation: none|syntactic|semantic]