# Test scripts


## [utils/test_original_text_finder.py](utils/test_original_text_finder.py)
- purpose: test if the original text indexes are correctly computed for highlighting original text of a single element in a domain description
- test data: domain description, original text, list of expected original text indexes
- output: list of actual original text indexes


<br />


## [utils/test_original_text_merger.py](utils/test_original_text_merger.py)
- purpose: test if we are correctly merging the original text indexes for highlighting in domain description all elements that the user has already modelled
- test data: list of original text indexes with their labels, list of expected original text indexes with their labels
- output: list of actual merged original text indexes with their corresponding labels


<br />


## [utils/test_convention_convertor.py](utils/test_convention_convertor.py)
- purpose: test if we are correctly converting names into the standard convention because the LLM generates element names in any convention and we convert them into the standard convention for consistency
- test data: name in any convention
- output: corresponding name in the standard convention


<br />


## [utils/test_text_utility.py](utils/test_text_utility.py)
- purpose: test if we correctly detect sentences that start with a bullet point marker, because the text splitter prepends the text before a list to each of its bullet points
- test data: text with or without a bullet point marker, including an empty string and sentences that start like a marker, such as "Mr. Smith ..." or "No. 5 ..."
- output: whether the text starts with a bullet point marker
