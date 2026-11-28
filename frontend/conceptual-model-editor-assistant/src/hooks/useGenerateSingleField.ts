import { useRecoilValue, useSetRecoilState } from "recoil"
import { Field, ItemType, UserChoiceSingleField, UserChoiceItem } from "../definitions/utility"
import { snapshotDomainDescription, snapshotTextFilteringVariation } from "../utils/snapshot"
import { SUGGEST_SINGLE_FIELD_URL } from "../definitions/urls"
import { SingleFieldSuggestionBody } from "../definitions/fetch"
import { editDialogErrorMsgState } from "../atoms/dialogs"
import { domainDescriptionState, isIgnoreDomainDescriptionState } from "../atoms/domainDescription"
import { regeneratedOriginalTextIndexesState } from "../atoms/originalTextIndexes"
import { domainDescriptionSnapshotsState, itemSnapshotState, textFilteringVariationSnapshotsState } from "../atoms/snapshots"
import { regeneratedItemState, fieldToLoadState } from "../atoms/suggestions"
import { textFilteringVariationState } from "../atoms/textFiltering"
import { itemTypeToUserChoice } from "../utils/utility"
import { ItemSnapshot } from "../definitions/snapshots"
import { streamJsonLines } from "../utils/streamJsonLines"


interface SingleFieldResponse extends Partial<Record<Field, string | number[]>>
{
    [Field.ORIGINAL_TEXT_INDEXES]: number[]
}


const useGenerateSingleField = () =>
{
    const domainDescription = useRecoilValue(domainDescriptionState)
    const isIgnoreDomainDescription = useRecoilValue(isIgnoreDomainDescriptionState)
    const textFilteringVariation = useRecoilValue(textFilteringVariationState)

    const setRegeneratedItem = useSetRecoilState(regeneratedItemState)
    const setSnapshotDomainDescription = useSetRecoilState(domainDescriptionSnapshotsState)
    const setSnapshotTextFilteringVariation = useSetRecoilState(textFilteringVariationSnapshotsState)
    const setSnapshotItem = useSetRecoilState(itemSnapshotState)
    const setRegeneratedOriginalTextIndexes = useSetRecoilState(regeneratedOriginalTextIndexesState)

    const setFieldToLoad = useSetRecoilState(fieldToLoadState)

    const setErrorMessage = useSetRecoilState(editDialogErrorMsgState)
    

    const onGenerateField = (itemType: ItemType, name: string, description: string, originalText: string, sourceClass: string, targetClass: string, field: Field) =>
    {
        let currentDomainDescription = isIgnoreDomainDescription ? "" : domainDescription

        const isDisableDomainDescription = field === Field.NAME
        if (isDisableDomainDescription)
        {
            currentDomainDescription = ""
        }

        snapshotDomainDescription(UserChoiceSingleField.SINGLE_FIELD, currentDomainDescription, setSnapshotDomainDescription)
        snapshotTextFilteringVariation(UserChoiceSingleField.SINGLE_FIELD, textFilteringVariation, setSnapshotTextFilteringVariation)

        if (Field.NAME === field)
        {
            const item : ItemSnapshot = { [Field.NAME]: name, [Field.DESCRIPTION]: description, [Field.ORIGINAL_TEXT]: originalText }
            setSnapshotItem(item)
        }

    
        const userChoice = itemTypeToUserChoice(itemType)
    
        if (userChoice === UserChoiceItem.CLASSES)
        {
            sourceClass = name
        }

        const bodyData: SingleFieldSuggestionBody = {
            name: name, description: description, originalText: originalText, sourceClass: sourceClass, targetClass: targetClass,
            field: field, userChoice: userChoice, domainDescription: currentDomainDescription,
            textFilteringVariation: textFilteringVariation
        }

        const bodyDataJSON = JSON.stringify(bodyData)
    
        setErrorMessage("")
        setFieldToLoad(fieldsToLoad => [...fieldsToLoad, field])
        fetchStreamedDataGeneral(bodyDataJSON, field)
    }


    const fetchStreamedDataGeneral = (bodyDataJSON: string, field: Field) =>
    {
        streamJsonLines<SingleFieldResponse>(SUGGEST_SINGLE_FIELD_URL, bodyDataJSON, parsedData => onProcessStreamedDataGeneral(parsedData, field))
        .catch(error =>
        {
            console.error(error)
            const message = "Server is not responding"
            setErrorMessage(message)
        })
        .finally(() => setFieldToLoad(fields => fields.filter(currentField => currentField !== field)))
    }
    
    
    const onProcessStreamedDataGeneral = (parsedData: SingleFieldResponse, field: Field): void =>
    {
        setRegeneratedItem((regeneratedItem) =>
        {
            return { ...regeneratedItem, [field]: parsedData[field] }
        })

        if (field === Field.ORIGINAL_TEXT)
        {
            const originalTextIndexes = parsedData[Field.ORIGINAL_TEXT_INDEXES]
            setRegeneratedOriginalTextIndexes(originalTextIndexes)
        }
    }

    return { onGenerateField }
}

export default useGenerateSingleField