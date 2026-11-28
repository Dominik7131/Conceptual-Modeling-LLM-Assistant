from enum import StrEnum

CLASSES_BLACK_LIST = ["employee", "department", "manager"]

PRONOUNS_TO_DETECT = ["It", "He", "She", "This", "These", "The", "They"]


class UserChoice(StrEnum):
    CLASSES = "classes"
    ATTRIBUTES = "attributes"
    ASSOCIATIONS_ONE_KNOWN_CLASS = "associations1"
    ASSOCIATIONS_TWO_KNOWN_CLASSES = "associations2"
    SUMMARY_PLAIN_TEXT = "summaryPlainText"
    SUMMARY_DESCRIPTIONS = "summaryDescriptions"
    SINGLE_FIELD = "singleField"


class TextFilteringVariation(StrEnum):
    NONE = "none"
    SYNTACTIC = "syntactic"
    SEMANTIC = "semantic"


class DataType(StrEnum):
    STRING = "string"
    NUMBER = "number"
    TIME = "time"
    BOOLEAN = "boolean"


DEFINED_DATA_TYPES = [DataType.STRING, DataType.NUMBER, DataType.TIME, DataType.BOOLEAN]


class Field(StrEnum):
    IRI = "iri"
    NAME = "name"
    TITLE = "title"
    DOMAIN = "domain"
    RANGE = "range"
    DESCRIPTION = "description"
    ORIGINAL_TEXT = "originalText"
    ORIGINAL_TEXT_INDEXES = "originalTextIndexes"
    DATA_TYPE = "dataType"
    CARDINALITY = "cardinality"
    SOURCE_CLASS = "source"
    TARGET_CLASS = "target"


class FieldUI(StrEnum):
    NAME = "name"
    DESCRIPTION = "description"
    ORIGINAL_TEXT = "original text"
    ORIGINAL_TEXT_INDEXES = "original text indexes"
    DATA_TYPE = "data type"
    CARDINALITY = "cardinality"
    SOURCE_CLASS = "source class"
    TARGET_CLASS = "target class"
