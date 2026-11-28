# Tests


## [utils/test_original_text_finder.py](utils/test_original_text_finder.py)
- purpose: test if the original text indexes are correctly computed for highlighting original text of a single element in a domain description
- test data: domain description, original text, list of expected original text indexes


<br />


## [utils/test_original_text_merger.py](utils/test_original_text_merger.py)
- purpose: test if we are correctly merging the original text indexes for highlighting in domain description all elements that the user has already modelled
- test data: list of original text indexes with their labels, list of expected original text indexes with their labels


<br />


## [utils/test_convention_convertor.py](utils/test_convention_convertor.py)
- purpose: test if we are correctly converting names into the standard convention because the LLM generates element names in any convention and we convert them into the standard convention for consistency
- test data: name in any convention


<br />


## [utils/test_text_utility.py](utils/test_text_utility.py)
- purpose: test if we correctly detect sentences that start with a bullet point marker, because the text splitter prepends the text before a list to each of its bullet points
- test data: text with or without a bullet point marker, including an empty string and sentences that start like a marker, such as "Mr. Smith ..." or "No. 5 ..."


<br />


## [utils/test_llm_manager.py](utils/test_llm_manager.py)
- purpose: test if we keep, convert or remove each JSON object the LLM streams, because the LLM can answer invalid JSON, skip a required field or use any naming convention
- the LLM is replaced by a scripted stream, so no test calls an LLM
- test data: user choice, LLM output, list of expected items


<br />


## [api/routers](api/routers/)
- purpose: test each endpoint of the LLM assistant server through an HTTP client bound to the FastAPI app
- the LLM assistant and the prompt manager are replaced by the stubs in [api](api/), so no test loads a model, calls an LLM or reads a prompt file
- test data: a request body per endpoint, the scripted answer of the LLM assistant, the expected response or the expected saved JSON file


<br />


## [definitions/test_settings.py](definitions/test_settings.py)
- purpose: test if we load the settings from the `.env` file, keep the defaults without it and let an environment variable override it
- test data: `.env` file written to a temporary directory
