import { useSetRecoilState } from "recoil"
import { SUGGEST_SUMMARY_URL } from "../definitions/urls"
import { isLoadingSummaryDescriptionsState } from "../atoms/loadings"
import { summaryDescriptionsState } from "../atoms/summary"
import { SummaryClass } from "../definitions/summary"
import { Association } from "../definitions/conceptualModel"
import { streamJsonLines } from "../utils/streamJsonLines"


interface SummaryDescriptionsResponse
{
    classes?: SummaryClass[]
    associations?: Association[]
}


const useFetchSummaryDescriptions = () =>
{
    const setIsLoadingSummaryDescriptions = useSetRecoilState(isLoadingSummaryDescriptionsState)
    const setSummaryDescriptions = useSetRecoilState(summaryDescriptionsState)


    const fetchSummaryDescriptions = (bodyDataJSON : string) =>
    {
        setIsLoadingSummaryDescriptions(true)

        streamJsonLines<SummaryDescriptionsResponse>(SUGGEST_SUMMARY_URL, bodyDataJSON, parseSummaryDescriptions)
        .catch(error =>
        {
            console.error(error)
            alert("Error: request failed")
        })
        .finally(() => setIsLoadingSummaryDescriptions(false))
    }


    const parseSummaryDescriptions = (parsedData: SummaryDescriptionsResponse) =>
    {
        const associations = parsedData.associations ?? []
        let classes: SummaryClass[] = []

        if (parsedData.classes)
        {
            classes = parsedData.classes
        }
        else
        {
            console.error("Received unknown object: ", parsedData)
        }

        for (let index = 0; index < classes.length; index++)
        {
            if (!classes[index].hasOwnProperty("attributes"))
            {
                classes[index]["attributes"] = []
            }

            setSummaryDescriptions(previousSummary => ({
                ...previousSummary,
                classes: [...previousSummary.classes, classes[index]],
            }))
        }

        for (let index = 0; index < associations.length; index++)
        {
            setSummaryDescriptions(previousSummary => ({
                ...previousSummary,
                associations: [...previousSummary.associations, associations[index]],
            }))
        }
    }


    return { fetchSummaryDescriptions }
}

export default useFetchSummaryDescriptions