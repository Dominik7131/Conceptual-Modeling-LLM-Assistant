# API Endpoints

- the running server serves this documentation interactively at `/docs/swagger` and the OpenAPI schema at `/docs/openapi.json`
- a request body that does not match the endpoint's schema gets the response `422` with the list of the invalid parameters


**POST** /suggest/items

| Parameter | Mandatory  | Data type | Description  |
|---|---|---|---|
| userChoice  | yes |  string (`classes`, `attributes`, `associations1`, `associations2`) | The item types that the LLM should suggest. `associations1` means associations where the source class is provided, `associations2` means associations where both the source class and the target class is provided. |
| domainDescription  | yes | string | Solely based on this text the LLM generates suggestions. If `domainDescription=""` then the LLM generates 5 most relevant suggestions. |
| textFilteringVariation  | yes | string (`none`, `semantic`, `syntactic`) | Domain description filtering variation. The domain description is not filtered when `userChoice=classes`. |
| conceptualModel  | no  | object | The user's conceptual model in JSON format as specified by [this interface](https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/blob/1ae0b95bc5cd753fc5feba83c13df9b110ef9872/frontend/conceptual-model-editor-assistant/src/definitions/summary.ts#L10) to remove the LLM suggestions that are already modeled. |
| sourceClass  | no | string  | Name of the source class if `userChoice=attributes` or `userChoice=associations1` or `userChoice=associations2`. |
| targetClass  | no  | string | Name of the target class if `userChoice=associations2`.  |


<br/>

**Response**
- stream of JSON objects
- each JSON object contains the field `name`
    - if `domainDescription=""` then also contains `description`
    - else also contains `originalTextIndexes` and `originalText` except for `userChoice=classes`
        - `associations` also contain field `source` as source class and `target` as target class

- note: our prompts with `dd` (domain description) inside their name usually contain examples of input and output so check out [our prompts](https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/tree/master/prompts) for examples
- warning: when buffering is not disabled, multiple JSON objects can be received in one response and then the basic JSON parsing functions such as `json.loads` in Python won't work because first it is needed to split the received string object by the newline character
<br/>
<br/>


**POST** /suggest/single_field
- for a given item's name and it's field the LLM generates this field's content

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| name      | yes       | string    | Item name.  |
| field     | yes       | string (`name`, `originalText`, `description`, `dataType`, `sourceCardinality`, `targetCardinality`) | Item field to suggest. |
| userChoice | yes      | string (`classes`, `attributes`, `associations1`, `associations2`) | Type of the item. |
| domainDescription     | yes     | string | Solely based on this text the LLM generates the output.
| textFilteringVariation | yes | string (`none`, `semantic`, `syntactic`) | Domain description filtering variation. |
| sourceClass  | no | string | Name of the source class when the userChoice `attribute` or `associations1` or `associations2` is provided. |
| targetClass  | no  | string | Name of the target target class when the userChoice `associations2` is provided. |
| description  | no | string | The description of the item when the field `name` is provided. |
| originalText  | no | string | The original text of the item when the field `name` is provided. |

<br/>

**Response**
- JSON object containing a single field named by the `field` parameter
- the response `504` means that the LLM did not answer within 10 seconds


<br/>
<br/>

**POST** /suggest/summary

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| summaryType | yes     | string (`summaryPlainText`, `summaryDescriptions`) | Type of the summary to suggest. |
| domainDescription | yes     | string | Solely based on this text the LLM generates the summary.
| conceptualModel | yes | object | Conceptual model in JSON format preferably as specified by [this interface](https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/blob/1ae0b95bc5cd753fc5feba83c13df9b110ef9872/frontend/conceptual-model-editor-assistant/src/definitions/summary.ts#L10). |
| style | no     | string | The style of the summary for the `summaryPlainText`. |

<br/>

**Response**
- if `userChoice=summaryPlainText` then a single JSON object with a single field `summary`
- otherwise a single JSON object as specified in [this prompt](https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/blob/1ae0b95bc5cd753fc5feba83c13df9b110ef9872/prompts/summaryDescriptions/.txt#L2)
- the response `504` means that the LLM did not answer within 20 seconds

<br/>
<br/>


**POST** /merge_original_texts
- used for merging original text indexes with their labels to highlight in the domain description the objects that the user already modeled in his conceptual model
- note: original text indexes for a given item denote the start and the end of this item context inside a domain description

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| originalTextIndexesObject          | yes  | object[] | List of JSON objects defined by [this interface](https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/blob/1ae0b95bc5cd753fc5feba83c13df9b110ef9872/frontend/conceptual-model-editor-assistant/src/definitions/originalTextIndexes.ts#L1). |

<br/>

**Response**
- JSON object in the same format as in the `originalTextIndexesObject` parameter

<br/>
<br/>


## Save endpoints
- used for saving user's liked and disliked suggestions
- all **POST** save endpoints return an empty JSON object

<br/>

**POST** /save/suggested_item

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| item          | yes | object | The item to save. |
| userChoice  | yes |  string (`classes`, `attributes`, `associations1`, `associations2`) | The user choice that was used to generate this item. |
| domainDescription | yes | string | The domain description that was used to generate this item. | The original domain description that the item was generated from
| textFilteringVariation  | yes | string (`none`, `semantic`, `syntactic`) | The filtering variation that was used to generate this item. |
| isPositive | yes | bool | True if the user liked this suggestion otherwise False.  |

<br/>

**POST** /save/suggested_single_field

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| fieldName      | yes       | string (`originalText`, `description`, `data type`, `sourceCardinality`, `targetCardinality`)    | Name of the item's field. |
| fieldText     | yes       | string    | Generated text of the item field. |
| userChoice | yes     | string (`classes`, `attributes`, `associations1`, `associations2`) | Type of the original suggestion. |
| domainDescription | yes     | string | The domain description that was used to generate this item. | The original domain description that the field was generated from. |
| textFilteringVariation  | yes | string (`none`, `semantic`, `syntactic`) | The filtering variation that the field was generated from. |
| isPositive  | yes | bool | True if the user liked this suggestion otherwise False.  |
| sourceClass  | no | string  | Name of the source class if `userChoice=attributes` or `userChoice=associations1` or `userChoice=associations2`. |
| targetClass  | no  | string | Name of the target class if `userChoice=associations2`.  |
| item  | no | object | The object with fields `description` and `originalText` that were used to generate the name suggestion. |

<br/>

**POST** /save/suggested_summary

| Parameter | Mandatory | Data type | Description |
|-----------|-----------|-----------|-------------|
| summaryType | yes     | string (`summaryPlainText`, `summaryDescriptions`) | Type of the summary. |
| summary | yes | object | The summary to save. |
| domainDescription | yes     | string | The exact domain description that was used to generate this item.
| conceptualModel | yes | object | The exact conceptual model in JSON format used to generate this summary. |
| isPositive  | yes | bool | True if the user liked the suggested summary otherwise False. |
| style | no    | string | The style that was used to generate the `summaryPlainText`. |

<br/>