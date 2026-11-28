import { useSetRecoilState } from "recoil"
import { SUGGEST_ITEMS_URL } from "../definitions/urls"
import { createIRIFromName } from "../utils/conceptualModel"
import { sidebarErrorMsgState } from "../atoms/sidebar"
import { itemTypesToLoadState, suggestedClassesState, suggestedAttributesState, suggestedAssociationsState } from "../atoms/suggestions"
import { Item, Attribute, Association } from "../definitions/conceptualModel"
import { ItemType, Field } from "../definitions/utility"
import { streamJsonLines } from "../utils/streamJsonLines"


const useFetchSuggestedItems = () =>
{
    const setItemTypesToLoad = useSetRecoilState(itemTypesToLoadState)

    const setSuggestedClasses = useSetRecoilState(suggestedClassesState)
    const setSuggestedAttributes = useSetRecoilState(suggestedAttributesState)
    const setSuggestedAssociations = useSetRecoilState(suggestedAssociationsState)

    const setErrorMessage = useSetRecoilState(sidebarErrorMsgState)


    const fetchSuggestedItems = (bodyDataJSON: string, sourceClassName: string, itemType: ItemType) =>
    {
      setItemTypesToLoad(previousItems => [...previousItems, itemType])
      setErrorMessage("")

      let isEmptyResponse = true

      streamJsonLines<Item>(SUGGEST_ITEMS_URL, bodyDataJSON, item =>
      {
        isEmptyResponse = false
        parseSuggestedItem(item, sourceClassName, itemType)
      })
      .then(() =>
      {
        if (isEmptyResponse)
        {
          const message = "No suggestions found"
          setErrorMessage(message)
        }
      })
      .catch(error =>
      {
        console.error(error)
        const errorMessage = `Backend error: ${error}\n\nFor more info check the console.`
        setErrorMessage(errorMessage)
      })
      .finally(() => setItemTypesToLoad(previousItems => previousItems.filter(currentItemType => currentItemType !== itemType)))
    }


  const parseSuggestedItem = (item: Item, sourceClassName: string, itemType: ItemType): void =>
  {
    item[Field.IRI] = createIRIFromName(item[Field.NAME])
    item[Field.TYPE] = itemType

    if (itemType === ItemType.CLASS)
    {
      setSuggestedClasses(previousSuggestedItems => {
        return [...previousSuggestedItems, item]
      })
    }


    if (itemType === ItemType.ATTRIBUTE)
    {
      let attribute: Attribute = item as Attribute
      const sourceClassIRI = createIRIFromName(sourceClassName)
      attribute[Field.SOURCE_CLASS] = sourceClassIRI

      setSuggestedAttributes(previousSuggestedItems => {
        return [...previousSuggestedItems, attribute]
      })
    }
    else if (itemType === ItemType.ASSOCIATION)
    {
      let association: Association = item as Association
      const sourceClassIRI = createIRIFromName(association[Field.SOURCE_CLASS])
      const targetClassIRI = createIRIFromName(association[Field.TARGET_CLASS])
      
      association[Field.SOURCE_CLASS] = sourceClassIRI
      association[Field.TARGET_CLASS] = targetClassIRI

      setSuggestedAssociations(previousSuggestedItems => {
        return [...previousSuggestedItems, association]
      })
    }
  }


  return { fetchSuggestedItems }
}

export default useFetchSuggestedItems